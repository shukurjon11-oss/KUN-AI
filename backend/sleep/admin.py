from django.contrib import admin

from .models import SleepLog


@admin.register(SleepLog)
class SleepLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "bedtime", "wake_time", "duration_hours", "quality")
    list_filter = ("quality", "date")
    search_fields = ("user__first_name", "user__last_name")
    date_hierarchy = "date"
