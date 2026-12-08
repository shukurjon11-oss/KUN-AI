from django.utils import timezone
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import IsNotBlocked

from .models import NotificationLog, ReminderSettings
from .services import send_due_reminders, send_telegram


class ReminderSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReminderSettings
        exclude = ["user", "updated_at", "last_reminder_at"]

    def validate_water_interval_minutes(self, value):
        if not 30 <= value <= 480:
            raise serializers.ValidationError("Suv oralig‘i 30 va 480 daqiqa oralig‘ida bo‘lishi kerak.")
        return value

    def validate_weekly_report_day(self, value):
        if not 0 <= value <= 6:
            raise serializers.ValidationError("Hafta kuni 0 (dushanba) va 6 (yakshanba) oralig‘ida bo‘lishi kerak.")
        return value

    def validate_weight_day(self, value):
        if not 0 <= value <= 6:
            raise serializers.ValidationError("Hafta kuni 0 (dushanba) va 6 (yakshanba) oralig‘ida bo‘lishi kerak.")
        return value

    def validate(self, attrs):
        start = attrs.get("water_start", getattr(self.instance, "water_start", None))
        end = attrs.get("water_end", getattr(self.instance, "water_end", None))
        if start and end and start >= end:
            raise serializers.ValidationError(
                {"water_end": "Tugash vaqti boshlanish vaqtidan keyin bo‘lishi kerak."}
            )
        quiet_start = attrs.get("quiet_start", getattr(self.instance, "quiet_start", None))
        quiet_end = attrs.get("quiet_end", getattr(self.instance, "quiet_end", None))
        if quiet_start and quiet_end and quiet_start == quiet_end:
            raise serializers.ValidationError(
                {"quiet_end": "Tinch soat boshlanishi va tugashi bir xil bo‘lmasligi kerak."}
            )
        return attrs


def settings_for(user):
    row, _ = ReminderSettings.objects.get_or_create(user=user)
    return row


class ReminderSettingsView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        return Response(ReminderSettingsSerializer(settings_for(request.user)).data)

    def patch(self, request):
        row = settings_for(request.user)
        serializer = ReminderSettingsSerializer(row, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ReminderOverviewView(APIView):
    """Eslatmalar markazi uchun bitta so‘rovda barcha ma’lumot."""

    permission_classes = [IsNotBlocked]

    def get(self, request):
        from django.conf import settings

        from accounts.models import Profile
        from common.progress import day_metrics
        from nutrition.services import calculate_targets
        from .services import upcoming_reminders

        row = settings_for(request.user)
        profile, _ = Profile.objects.get_or_create(user=request.user)
        targets = calculate_targets(profile)
        metrics = day_metrics(request.user, timezone.localdate())
        timeline = upcoming_reminders(row, limit=8)
        recent = NotificationLog.objects.filter(user=request.user, status=NotificationLog.STATUS_SENT)[:12]
        unread = NotificationLog.objects.filter(
            user=request.user, status=NotificationLog.STATUS_SENT, is_read=False
        ).count()

        return Response(
            {
                "settings": ReminderSettingsSerializer(row).data,
                "timeline": timeline,
                "next": timeline[0] if timeline else None,
                "telegram_connected": bool(request.user.telegram_id),
                "telegram_id": request.user.telegram_id,
                "bot_username": getattr(settings, "TELEGRAM_BOT_USERNAME", ""),
                "app_url": settings.TELEGRAM_MINI_APP_URL,
                "unread": unread,
                "recent": [
                    {
                        "id": item.id,
                        "kind": item.kind,
                        "title": item.title or item.kind,
                        "body": item.body,
                        "sent_at": item.sent_at,
                        "is_read": item.is_read,
                    }
                    for item in recent
                ],
                "today": {
                    "date": timezone.localdate(),
                    "calories": metrics["calories"],
                    "target_calories": targets["calories"],
                    "water_ml": metrics["water_ml"],
                    "goal_ml": targets["water_ml"],
                    "steps": metrics["steps"],
                    "sleep_hours": metrics["sleep_hours"],
                },
                "quiet": row.in_quiet_hours(timezone.localtime().time()),
                "snoozed_until": row.snooze_until,
            }
        )


class TestNotificationView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request):
        if not request.user.telegram_id:
            return Response(
                {"detail": "Telegram akkaunti bog‘lanmagan. @KunAIuz_bot orqali ro‘yxatdan o‘ting."},
                status=400,
            )
        name = request.user.first_name or "do‘stim"
        ok, error = send_telegram(
            request.user.telegram_id,
            "<b>🔔 Kun AI eslatmalari</b>\n\n"
            f"{name}, bu sinov xabari.\n"
            "Eslatmalar to‘g‘ri ulangan — endi kunlik reja bo‘yicha o‘z vaqtida xabar beramiz.",
            quick_actions=[[{"text": "⚙️ Sozlamalarni ochish", "callback_data": "rem:menu"}]],
        )
        if not ok:
            return Response({"detail": f"Xabar yuborilmadi: {error}"}, status=502)
        return Response({"detail": "Sinov xabari Telegramga yuborildi."})


class SnoozeView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request):
        from datetime import timedelta

        minutes = request.data.get("minutes", 60)
        try:
            minutes = int(minutes)
        except (TypeError, ValueError):
            return Response({"detail": "Daqiqa soni noto‘g‘ri."}, status=400)
        if not 5 <= minutes <= 24 * 60:
            return Response({"detail": "Jim turish 5 daqiqadan 24 soatgacha bo‘lishi mumkin."}, status=400)

        row = settings_for(request.user)
        row.snooze_until = timezone.now() + timedelta(minutes=minutes)
        row.snooze_kind = request.data.get("kind", "all")[:20]
        row.save(update_fields=["snooze_until", "snooze_kind", "updated_at"])
        return Response(
            {
                "detail": f"Eslatmalar {minutes} daqiqaga to‘xtatildi.",
                "snoozed_until": row.snooze_until,
            }
        )


class InboxView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        items = NotificationLog.objects.filter(
            user=request.user, status=NotificationLog.STATUS_SENT
        )[:50]
        return Response(
            {
                "unread": NotificationLog.objects.filter(
                    user=request.user, status=NotificationLog.STATUS_SENT, is_read=False
                ).count(),
                "items": [
                    {
                        "id": item.id,
                        "kind": item.kind,
                        "title": item.title or item.kind,
                        "body": item.body,
                        "sent_at": item.sent_at,
                        "is_read": item.is_read,
                    }
                    for item in items
                ],
            }
        )


class MarkInboxReadView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request):
        NotificationLog.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"detail": "Barcha bildirishnomalar o‘qilgan deb belgilandi."})


class RunRemindersView(APIView):
    """Qo‘lda tekshirish uchun (faqat xodimlar). Cron o‘rnini bosmaydi."""

    permission_classes = [IsNotBlocked]

    def post(self, request):
        if not request.user.is_staff:
            return Response({"detail": "Bu amal faqat administratorlar uchun."}, status=403)
        counters = send_due_reminders()
        return Response({"detail": "Eslatmalar tekshirildi.", "counters": counters})
