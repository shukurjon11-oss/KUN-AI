from django.conf import settings
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from common.permissions import IsNotBlocked
from nutrition.services import calculate_targets

from .models import Profile, User, WeightEntry
from .serializers import (
    MeSerializer,
    MeUpdateSerializer,
    OnboardingSerializer,
    ProfileSerializer,
    WeightEntrySerializer,
)
from .telegram_auth import InitDataError, validate_init_data


def issue_tokens(user) -> dict:
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


class TelegramAuthView(APIView):
    """Exchanges signed Telegram initData for a JWT pair."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth"

    def post(self, request):
        init_data = (request.data.get("init_data") or "").strip()
        if not init_data:
            return Response(
                {"detail": "Telegram ma’lumotlari yuborilmadi.", "setup_required": True},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not settings.TELEGRAM_BOT_TOKEN:
            return Response(
                {
                    "detail": "Telegram bot tokeni hali sozlanmagan. README.md dagi sozlash yo‘riqnomasiga qarang.",
                    "setup_required": True,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        try:
            verified = validate_init_data(
                init_data,
                settings.TELEGRAM_BOT_TOKEN,
                settings.TELEGRAM_AUTH_MAX_AGE_SECONDS,
            )
        except InitDataError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)

        tg_user = verified["user"]
        telegram_id = int(tg_user["id"])
        defaults = {
            "username": f"tg{telegram_id}",
            "first_name": (tg_user.get("first_name") or "")[:150],
            "last_name": (tg_user.get("last_name") or "")[:150],
        }
        user, created = User.objects.get_or_create(telegram_id=telegram_id, defaults=defaults)
        if created:
            user.set_unusable_password()
            user.save(update_fields=["password"])
        else:
            changed = []
            if not user.first_name and defaults["first_name"]:
                user.first_name = defaults["first_name"]
                changed.append("first_name")
            if not user.last_name and defaults["last_name"]:
                user.last_name = defaults["last_name"]
                changed.append("last_name")
            if changed:
                user.save(update_fields=changed)

        if user.is_blocked:
            return Response(
                {"detail": "Akkauntingiz bloklangan. Qo‘llab-quvvatlash xizmatiga murojaat qiling."},
                status=status.HTTP_403_FORBIDDEN,
            )

        Profile.objects.get_or_create(user=user)
        from notifications.models import ReminderSettings

        ReminderSettings.objects.get_or_create(user=user)
        tokens = issue_tokens(user)
        return Response(
            {
                **tokens,
                "user": MeSerializer(user).data,
                "dev_mode": False,
            }
        )


class DevLoginView(APIView):
    """Local development login. Disabled unless ALLOW_DEV_LOGIN is enabled."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth"

    def post(self, request):
        if not settings.ALLOW_DEV_LOGIN:
            return Response(
                {"detail": "Demo kirish o‘chirilgan. Telegram orqali kiring."},
                status=status.HTTP_403_FORBIDDEN,
            )
        user, _ = User.objects.get_or_create(
            username="demo",
            defaults={"first_name": "Demo", "last_name": "Foydalanuvchi", "is_staff": False},
        )
        Profile.objects.get_or_create(user=user)
        tokens = issue_tokens(user)
        return Response(
            {
                **tokens,
                "user": MeSerializer(user).data,
                "dev_mode": True,
                "warning": "Demo rejim: ma’lumotlar faqat shu qurilmadagi bazaga yoziladi.",
            }
        )


class MeView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        return Response(MeSerializer(request.user).data)

    def patch(self, request):
        serializer = MeUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(MeSerializer(request.user).data)


class ProfileView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return Response(
            {
                "profile": ProfileSerializer(profile).data,
                "targets": calculate_targets(profile),
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
            }
        )

    def patch(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        user_changed = []
        if "first_name" in request.data:
            request.user.first_name = str(request.data["first_name"]).strip()[:150]
            user_changed.append("first_name")
        if "last_name" in request.data:
            request.user.last_name = str(request.data["last_name"]).strip()[:150]
            user_changed.append("last_name")
        if user_changed:
            request.user.save(update_fields=user_changed)

        return Response(
            {
                "profile": ProfileSerializer(profile).data,
                "targets": calculate_targets(profile),
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
            }
        )


class OnboardingView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request):
        serializer = OnboardingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        user.first_name = data["first_name"]
        user.last_name = data["last_name"]
        user.save(update_fields=["first_name", "last_name"])

        profile, _ = Profile.objects.get_or_create(user=user)
        for field in [
            "age",
            "gender",
            "height_cm",
            "current_weight_kg",
            "target_weight_kg",
            "activity_level",
            "goal",
        ]:
            setattr(profile, field, data[field])
        profile.health_notes = data.get("health_notes", "")
        profile.has_medical_condition = data.get("has_medical_condition", False)
        profile.is_pregnant = data.get("is_pregnant", False)
        profile.has_injury = data.get("has_injury", False)
        profile.onboarding_completed = True
        profile.save()

        WeightEntry.objects.update_or_create(
            user=user,
            measured_at=timezone.localdate(),
            defaults={"weight_kg": profile.current_weight_kg},
        )

        return Response(
            {
                "profile": ProfileSerializer(profile).data,
                "targets": calculate_targets(profile),
                "first_name": user.first_name,
                "last_name": user.last_name,
            },
            status=status.HTTP_200_OK,
        )


class WeightEntryListCreateView(generics.ListCreateAPIView):
    serializer_class = WeightEntrySerializer
    permission_classes = [IsNotBlocked]

    def get_queryset(self):
        return WeightEntry.objects.filter(user=self.request.user).order_by("measured_at")
