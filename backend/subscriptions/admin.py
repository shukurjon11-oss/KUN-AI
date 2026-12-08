from django.contrib import admin

from .models import Payment, Plan, Subscription


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "price_uzs",
        "daily_analysis_limit",
        "has_ai_chat",
        "chat_daily_limit",
        "is_active",
    )
    list_editable = ("price_uzs", "daily_analysis_limit", "is_active")
    ordering = ("sort_order",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "period", "started_at", "expires_at", "is_active")
    list_filter = ("plan", "is_active", "period")
    search_fields = ("user__first_name", "user__last_name", "user__telegram_id")
    date_hierarchy = "created_at"


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "plan", "amount_uzs", "provider", "status", "created_at", "paid_at")
    list_filter = ("status", "provider", "plan")
    search_fields = ("user__first_name", "user__last_name", "external_id")
    date_hierarchy = "created_at"
    readonly_fields = ("created_at", "paid_at")
