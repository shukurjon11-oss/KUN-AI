from django.contrib import admin

from .models import ActivityLog, Exercise, WorkoutSession


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("name_uz", "category", "level", "sets", "reps", "audience", "is_active")
    list_filter = ("category", "level", "audience", "is_active")
    search_fields = ("name_uz",)


@admin.register(WorkoutSession)
class WorkoutSessionAdmin(admin.ModelAdmin):
    list_display = ("user", "name", "started_at", "duration_minutes", "completed")
    list_filter = ("completed", "started_at")
    search_fields = ("user__first_name", "user__last_name", "name")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "steps", "workout_minutes")
    list_filter = ("date",)
    date_hierarchy = "date"
