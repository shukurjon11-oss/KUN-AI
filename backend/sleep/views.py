from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Profile
from common.permissions import IsNotBlocked
from nutrition.services import calculate_targets

from .models import SleepLog


class SleepLogSerializer(serializers.ModelSerializer):
    quality_label = serializers.CharField(source="get_quality_display", read_only=True)

    class Meta:
        model = SleepLog
        fields = [
            "id",
            "date",
            "bedtime",
            "wake_time",
            "duration_hours",
            "quality",
            "quality_label",
            "note",
        ]
        read_only_fields = ["date", "duration_hours"]

    def validate(self, attrs):
        bedtime = attrs.get("bedtime")
        wake_time = attrs.get("wake_time")
        if bedtime and wake_time:
            if wake_time <= bedtime:
                raise serializers.ValidationError(
                    {"wake_time": "Uyg‘onish vaqti uxlash vaqtidan keyin bo‘lishi kerak."}
                )
            hours = (wake_time - bedtime).total_seconds() / 3600
            if hours > 24:
                raise serializers.ValidationError(
                    {"wake_time": "Uyqu davomiyligi 24 soatdan oshmasligi kerak."}
                )
            if wake_time > timezone.now() + timedelta(minutes=5):
                raise serializers.ValidationError(
                    {"wake_time": "Kelajakdagi uyg‘onish vaqtini kiritib bo‘lmaydi."}
                )
        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        log, _ = SleepLog.objects.update_or_create(
            user=user,
            date=timezone.localtime(validated_data["wake_time"]).date(),
            defaults=validated_data,
        )
        log.save()
        return log

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


def sleep_stats(user, days: int = 7) -> dict:
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    start = timezone.localdate() - timedelta(days=days - 1)
    logs = SleepLog.objects.filter(user=user, date__gte=start).order_by("date")
    by_date = {log.date: log for log in logs}
    series = []
    for offset in range(days):
        day = start + timedelta(days=offset)
        log = by_date.get(day)
        series.append(
            {
                "date": day.isoformat(),
                "hours": float(log.duration_hours) if log else 0,
                "quality": log.quality if log else None,
            }
        )
    recorded = [item["hours"] for item in series if item["hours"] > 0]
    average = round(sum(recorded) / len(recorded), 1) if recorded else 0
    return {
        "series": series,
        "average_hours": average,
        "nights_recorded": len(recorded),
        "recommended_min": targets["sleep_hours_min"],
        "recommended_max": targets["sleep_hours_max"],
        "latest": SleepLogSerializer(logs.last()).data if logs.exists() else None,
    }


class SleepListCreateView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        days = min(90, max(1, int(request.query_params.get("days", 7))))
        return Response(sleep_stats(request.user, days))

    def post(self, request):
        serializer = SleepLogSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        log = serializer.save()
        return Response(
            {"sleep": SleepLogSerializer(log).data, "stats": sleep_stats(request.user, 7)},
            status=201,
        )


class SleepDetailView(APIView):
    permission_classes = [IsNotBlocked]

    def delete(self, request, log_id):
        deleted, _ = SleepLog.objects.filter(id=log_id, user=request.user).delete()
        if not deleted:
            return Response({"detail": "Uyqu yozuvi topilmadi."}, status=404)
        return Response({"stats": sleep_stats(request.user, 7)})


class SleepRecommendationView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        targets = calculate_targets(profile)
        return Response(
            {
                "recommended_min": targets["sleep_hours_min"],
                "recommended_max": targets["sleep_hours_max"],
                "bedtime_hint": "22:30",
                "tips": [
                    "Uxlashdan 1 soat oldin og‘ir ovqat va kofe ichmang.",
                    "Xonani salqin va qorong‘i saqlang.",
                    "Har kuni bir vaqtda uxlashga harakat qiling.",
                ],
                "safety_notice": (
                    "Uyqu muammosi uzoq davom etsa, shifokorga murojaat qiling."
                ),
            }
        )
