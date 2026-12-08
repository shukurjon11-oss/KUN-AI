from django.contrib import admin

from .models import WaterLog


@admin.register(WaterLog)
class WaterLogAdmin(admin.ModelAdmin):
    list_display = ("user", "amount_ml", "date", "logged_at")
    list_filter = ("date",)
    search_fields = ("user__first_name", "user__last_name")
    date_hierarchy = "date"
