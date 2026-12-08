from django.contrib import admin, messages

from .models import Broadcast, NotificationLog, ReminderSettings
from .services import send_broadcast


@admin.register(ReminderSettings)
class ReminderSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "water_enabled",
        "meals_enabled",
        "workout_enabled",
        "sleep_enabled",
        "daily_report_enabled",
        "weekly_report_enabled",
        "smart_enabled",
        "quiet_hours_enabled",
        "snooze_until",
    )
    list_filter = ("water_enabled", "meals_enabled", "workout_enabled", "sleep_enabled", "smart_enabled")
    search_fields = ("user__first_name", "user__last_name", "user__telegram_id")


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("dedupe_key", "user", "kind", "status", "sent_at")
    list_filter = ("kind", "status", "sent_at")
    search_fields = ("dedupe_key", "user__first_name", "user__last_name")
    readonly_fields = ("user", "kind", "dedupe_key", "title", "body", "status", "error", "sent_at")
    date_hierarchy = "sent_at"


@admin.register(Broadcast)
class BroadcastAdmin(admin.ModelAdmin):
    list_display = ("title", "audience", "recipients_count", "created_at", "sent_at")
    list_filter = ("audience", "sent_at")
    readonly_fields = ("sent_at", "recipients_count", "created_at")
    actions = ["send_now"]

    @admin.action(description="Tanlangan xabarlarni Telegram orqali yuborish")
    def send_now(self, request, queryset):
        sent = 0
        for broadcast in queryset.filter(sent_at__isnull=True):
            count = send_broadcast(broadcast)
            sent += count
        self.message_user(
            request,
            f"{sent} ta foydalanuvchiga xabar yuborildi.",
            level=messages.SUCCESS if sent else messages.WARNING,
        )
