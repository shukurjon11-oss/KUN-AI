from django.contrib import admin

from .models import FoodItem, MealAnalysisLog, MealEntry


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = (
        "name_uz",
        "category",
        "calories_per_100g",
        "protein_per_100g",
        "fat_per_100g",
        "carbs_per_100g",
    )
    list_filter = ("category",)
    search_fields = ("name_uz", "aliases")


@admin.register(MealEntry)
class MealEntryAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "meal_type", "calories", "date", "source", "created_at")
    list_filter = ("meal_type", "source", "date")
    search_fields = ("name", "user__first_name", "user__last_name")
    date_hierarchy = "date"


@admin.register(MealAnalysisLog)
class MealAnalysisLogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "meal_type",
        "status",
        "confidence",
        "success",
        "provider",
        "tokens_used",
        "created_at",
    )
    list_filter = ("status", "success", "meal_type", "created_at")
    search_fields = ("user__first_name", "user__last_name", "user__telegram_id")
    readonly_fields = ("result", "error", "provider", "confidence", "tokens_used", "created_at")
    date_hierarchy = "created_at"
