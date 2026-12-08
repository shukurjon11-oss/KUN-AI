import logging

from django.conf import settings
from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_date
from PIL import Image, UnidentifiedImageError
from rest_framework import mixins, status, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from common.ai import AINotConfigured, AIProviderError
from common.permissions import IsNotBlocked
from subscriptions.services import (
    daily_analysis_usage,
    enforce_analysis_limit,
    plan_snapshot,
)

from .ai import analyze_food_image
from .models import MEAL_TYPES, FoodItem, MealAnalysisLog, MealEntry
from .serializers import (
    FoodItemSerializer,
    MealEntrySerializer,
    MealEntryWriteSerializer,
    SaveAnalysisSerializer,
)
from .services import day_summary

logger = logging.getLogger("kunai.meals")

ALLOWED_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}


def _client_error(message, code=status.HTTP_400_BAD_REQUEST, extra=None):
    payload = {"detail": message}
    if extra:
        payload.update(extra)
    return Response(payload, status=code)


class AnalyzeMealView(APIView):
    """Uploads a food photo, enforces the plan limit, returns a preview."""

    permission_classes = [IsNotBlocked]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    throttle_scope = "analyze"

    def post(self, request):
        usage = enforce_analysis_limit(request.user)

        upload = request.FILES.get("image")
        if not upload:
            return _client_error("Ovqat rasmini yuklang.")
        if upload.size > settings.AI_MAX_IMAGE_MB * 1024 * 1024:
            return _client_error(f"Rasm hajmi {settings.AI_MAX_IMAGE_MB} MB dan oshmasligi kerak.")

        content_type = (upload.content_type or "").lower()
        if content_type not in ALLOWED_TYPES:
            return _client_error("Faqat JPG, PNG yoki WEBP formatdagi rasm qabul qilinadi.")

        try:
            image = Image.open(upload)
            image.verify()
            upload.seek(0)
            image_bytes = upload.read()
            upload.seek(0)
        except (UnidentifiedImageError, OSError):
            return _client_error("Rasm fayli shikastlangan yoki noto‘g‘ri formatda.")

        meal_type = request.data.get("meal_type") or "lunch"
        if meal_type not in dict(MEAL_TYPES):
            meal_type = "lunch"

        log = MealAnalysisLog.objects.create(
            user=request.user, image=upload, meal_type=meal_type
        )

        try:
            result = analyze_food_image(image_bytes, content_type)
        except AINotConfigured:
            log.error = "AI_API_KEY sozlanmagan"
            log.save(update_fields=["error"])
            return _client_error(
                "AI ovqat tahlili hali sozlanmagan: backend/.env faylida AI_API_KEY kiriting "
                "yoki qo‘lda kiritishdan foydalaning.",
                code=status.HTTP_503_SERVICE_UNAVAILABLE,
                extra={
                    "setup_required": True,
                    "manual_entry_available": True,
                    "setup_steps": [
                        "AI_API_KEY ni backend/.env ga qo‘shing (OpenAI yoki mos provayder kaliti).",
                        "AI_BASE_URL va AI_VISION_MODEL ni kerak bo‘lsa o‘zgartiring.",
                        "Serverni qayta ishga tushiring.",
                    ],
                },
            )
        except (AIProviderError, ValueError) as exc:
            log.error = str(exc)[:500]
            log.save(update_fields=["error"])
            return _client_error(
                str(exc) or "AI tahlili bajarilmadi.",
                code=status.HTTP_502_BAD_GATEWAY,
                extra={"manual_entry_available": True},
            )

        log.result = result
        log.provider = result.get("provider", "")
        log.confidence = result.get("confidence")
        log.tokens_used = result.get("tokens_used", 0)
        log.success = True
        log.save(update_fields=["result", "provider", "confidence", "tokens_used", "success"])

        return Response(
            {
                "analysis_id": log.id,
                "analysis": result,
                "meal_type": meal_type,
                "image_url": request.build_absolute_uri(log.image.url),
                "usage": daily_analysis_usage(request.user),
                "plan": plan_snapshot(request.user)["plan"],
                "disclaimer": "AI natijalari taxminiy. Porsiya va tarkibni tekshirib tahrirlang.",
                "limit_before_request": usage,
            }
        )


class SaveAnalysisView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request):
        serializer = SaveAnalysisSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        log = self.context_log = serializer.context["analysis"]
        result = log.result or {}

        entry = MealEntry.objects.create(
            user=request.user,
            name=(data.get("name") or result.get("dish_name") or "Taom")[:200],
            meal_type=data["meal_type"],
            portion_grams=data.get("portion_grams") or result.get("portion_grams") or 0,
            calories=data.get("calories")
            if data.get("calories") is not None
            else result.get("calories", 0),
            protein_g=data.get("protein_g")
            if data.get("protein_g") is not None
            else result.get("protein_g", 0),
            fat_g=data.get("fat_g") if data.get("fat_g") is not None else result.get("fat_g", 0),
            carbs_g=data.get("carbs_g")
            if data.get("carbs_g") is not None
            else result.get("carbs_g", 0),
            image=log.image,
            source=MealEntry.SOURCE_AI,
            ai_confidence=result.get("confidence"),
            ai_advice=result.get("advice", ""),
            consumed_at=data.get("consumed_at") or timezone.now(),
        )

        log.status = MealAnalysisLog.STATUS_SAVED
        log.saved_meal = entry
        log.save(update_fields=["status", "saved_meal"])

        return Response(
            {
                "meal": MealEntrySerializer(entry, context={"request": request}).data,
                "summary": day_summary(request.user, entry.date),
            },
            status=status.HTTP_201_CREATED,
        )


class MealViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsNotBlocked]

    def get_queryset(self):
        queryset = MealEntry.objects.filter(user=self.request.user)
        day_param = self.request.query_params.get("date")
        day = parse_date(day_param) if day_param else timezone.localdate()
        if not day:
            day = timezone.localdate()
        return queryset.filter(date=day).order_by("consumed_at")

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return MealEntryWriteSerializer
        return MealEntrySerializer

    def create(self, request, *args, **kwargs):
        serializer = MealEntryWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        entry = MealEntry.objects.create(
            user=request.user,
            name=data["name"][:200],
            meal_type=data["meal_type"],
            portion_grams=data.get("portion_grams", 100),
            calories=data.get("calories", 0),
            protein_g=data.get("protein_g", 0),
            fat_g=data.get("fat_g", 0),
            carbs_g=data.get("carbs_g", 0),
            consumed_at=data.get("consumed_at") or timezone.now(),
            source=MealEntry.SOURCE_MANUAL,
        )
        return Response(
            {
                "meal": MealEntrySerializer(entry, context={"request": request}).data,
                "summary": day_summary(request.user, entry.date),
            },
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        entry = self.get_object()
        serializer = MealEntryWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        entry.name = data.get("name") or entry.name
        entry.meal_type = data["meal_type"]
        entry.portion_grams = data.get("portion_grams", entry.portion_grams)
        entry.calories = data.get("calories", entry.calories)
        entry.protein_g = data.get("protein_g", entry.protein_g)
        entry.fat_g = data.get("fat_g", entry.fat_g)
        entry.carbs_g = data.get("carbs_g", entry.carbs_g)
        if data.get("consumed_at"):
            entry.consumed_at = data["consumed_at"]
        entry.save()
        return Response(MealEntrySerializer(entry, context={"request": request}).data)

    def destroy(self, request, *args, **kwargs):
        entry = self.get_object()
        entry.image.delete(save=False)
        entry.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TodayMealsView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        day_param = request.query_params.get("date")
        day = parse_date(day_param) if day_param else timezone.localdate()
        if not day:
            return _client_error("Sana formati noto‘g‘ri. YYYY-MM-DD ko‘rinishida yuboring.")
        entries = MealEntry.objects.filter(user=request.user, date=day).order_by("consumed_at")
        return Response(
            {
                "meals": MealEntrySerializer(entries, many=True, context={"request": request}).data,
                "summary": day_summary(request.user, day),
            }
        )


class FoodSearchView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        query = (request.query_params.get("q") or "").strip()
        queryset = FoodItem.objects.all()
        if query:
            queryset = queryset.filter(
                Q(name_uz__icontains=query) | Q(aliases__icontains=query)
            )
        return Response({"foods": FoodItemSerializer(queryset[:40], many=True).data})


class UsageView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        return Response(plan_snapshot(request.user))
