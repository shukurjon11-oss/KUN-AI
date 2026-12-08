from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Profile, User, WeightEntry


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = "Profil"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = (
        "id",
        "display_name",
        "telegram_id",
        "phone",
        "is_blocked",
        "is_staff",
        "date_joined",
    )
    list_filter = ("is_blocked", "is_staff", "profile__goal", "profile__gender")
    search_fields = ("first_name", "last_name", "username", "phone", "telegram_id")
    actions = ["block_users", "unblock_users"]

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Kun AI", {"fields": ("telegram_id", "phone", "is_blocked")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Kun AI", {"fields": ("telegram_id", "phone", "is_blocked")}),
    )

    @admin.action(description="Tanlangan foydalanuvchilarni bloklash")
    def block_users(self, request, queryset):
        updated = queryset.update(is_blocked=True)
        self.message_user(request, f"{updated} ta foydalanuvchi bloklandi.")

    @admin.action(description="Blokdan chiqarish")
    def unblock_users(self, request, queryset):
        updated = queryset.update(is_blocked=False)
        self.message_user(request, f"{updated} ta foydalanuvchi blokdan chiqarildi.")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "age", "gender", "goal", "current_weight_kg", "bmi", "onboarding_completed")
    list_filter = ("gender", "goal", "activity_level", "onboarding_completed")
    search_fields = ("user__first_name", "user__last_name", "user__telegram_id")


@admin.register(WeightEntry)
class WeightEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "weight_kg", "measured_at")
    list_filter = ("measured_at",)
    search_fields = ("user__first_name", "user__last_name")
