from datetime import date

from django.db.models import Sum
from django.utils import timezone

from accounts.models import Profile
from nutrition.services import calculate_targets

from .models import MEAL_TYPES, MealEntry


def day_meals(user, day: date | None = None):
    day = day or timezone.localdate()
    return MealEntry.objects.filter(user=user, date=day)


def day_totals(user, day: date | None = None) -> dict:
    aggregate = day_meals(user, day).aggregate(
        calories=Sum("calories"),
        protein=Sum("protein_g"),
        fat=Sum("fat_g"),
        carbs=Sum("carbs_g"),
    )
    return {
        "calories": aggregate["calories"] or 0,
        "protein_g": float(aggregate["protein"] or 0),
        "fat_g": float(aggregate["fat"] or 0),
        "carbs_g": float(aggregate["carbs"] or 0),
    }


def meals_by_type(user, day: date | None = None) -> list:
    entries = day_meals(user, day).order_by("consumed_at")
    groups = {key: [] for key, _ in MEAL_TYPES}
    for entry in entries:
        groups.setdefault(entry.meal_type, []).append(entry)
    return [{"type": key, "label": label, "meals": groups.get(key, [])} for key, label in MEAL_TYPES]


def day_summary(user, day: date | None = None) -> dict:
    day = day or timezone.localdate()
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    totals = day_totals(user, day)
    remaining = max(0, targets["calories"] - totals["calories"])
    percent = min(100, round(totals["calories"] / targets["calories"] * 100)) if targets["calories"] else 0
    return {
        "date": day,
        "totals": totals,
        "targets": targets,
        "remaining_calories": remaining,
        "calorie_percent": percent,
        "meal_count": day_meals(user, day).count(),
    }
