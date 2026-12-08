from django.db.models import Sum
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Profile
from common.permissions import IsNotBlocked
from nutrition.services import calculate_targets

from .models import WaterLog


class WaterLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaterLog
        fields = ["id", "amount_ml", "logged_at"]


class WaterLogCreateSerializer(serializers.Serializer):
    amount_ml = serializers.IntegerField(min_value=50, max_value=2000, default=250)
    logged_at = serializers.DateTimeField(required=False)

    def validate_logged_at(self, value):
        if value and value > timezone.now():
            raise serializers.ValidationError("Kelajak vaqti uchun yozuv qo‘shib bo‘lmaydi.")
        return value


def water_payload(user, day=None):
    day = day or timezone.localdate()
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    logs = WaterLog.objects.filter(user=user, date=day).order_by("-logged_at")
    total = logs.aggregate(total=Sum("amount_ml"))["total"] or 0
    goal = targets["water_ml"]
    return {
        "date": day,
        "total_ml": total,
        "goal_ml": goal,
        "remaining_ml": max(0, goal - total),
        "percent": min(100, round(total / goal * 100)) if goal else 0,
        "glasses": round(total / 250, 1),
        "logs": WaterLogSerializer(logs[:50], many=True).data,
        "is_estimate": False,
    }


class WaterTodayView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        return Response(water_payload(request.user))


class WaterAddView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request):
        serializer = WaterLogCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        WaterLog.objects.create(
            user=request.user,
            amount_ml=data["amount_ml"],
            logged_at=data.get("logged_at") or timezone.now(),
        )
        return Response(water_payload(request.user), status=status.HTTP_201_CREATED)


class WaterDeleteView(APIView):
    permission_classes = [IsNotBlocked]

    def delete(self, request, log_id):
        deleted, _ = WaterLog.objects.filter(id=log_id, user=request.user).delete()
        if not deleted:
            return Response({"detail": "Yozuv topilmadi."}, status=status.HTTP_404_NOT_FOUND)
        return Response(water_payload(request.user))
