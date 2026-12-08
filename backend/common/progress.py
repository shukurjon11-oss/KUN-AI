"""Kun AI — umumiy progress hisoblagichlari.

Dashboard, eslatmalar va Telegram hisobotlari bir xil formuladan foydalanadi:
kaloriya maqsad oralig‘ida, suv 90% dan ko‘p, 5 000 qadam va yetarli uyqu.
"""
from __future__ import annotations

from datetime import date, timedelta

from django.db.models import Sum
from django.utils import timezone

from hydration.models import WaterLog
from meals.models import MealEntry
from sleep.models import SleepLog
from workouts.models import ActivityLog, WorkoutSession

WEEKDAY_LABELS = ["Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"]
WEEKDAY_FULL = [
    "Dushanba",
    "Seshanba",
    "Chorshanba",
    "Payshanba",
    "Juma",
    "Shanba",
    "Yakshanba",
]


def day_metrics(user, day: date) -> dict:
    meal_row = MealEntry.objects.filter(user=user, date=day).aggregate(
        calories=Sum("calories"),
        protein=Sum("protein_g"),
        fat=Sum("fat_g"),
        carbs=Sum("carbs_g"),
    )
    water = (
        WaterLog.objects.filter(user=user, date=day).aggregate(total=Sum("amount_ml"))["total"] or 0
    )
    activity = ActivityLog.objects.filter(user=user, date=day).first()
    sleep = SleepLog.objects.filter(user=user, date=day).first()
    workouts = WorkoutSession.objects.filter(
        user=user, completed=True, started_at__date=day
    ).count()
    meals = MealEntry.objects.filter(user=user, date=day).count()
    return {
        "calories": meal_row["calories"] or 0,
        "protein_g": float(meal_row["protein"] or 0),
        "fat_g": float(meal_row["fat"] or 0),
        "carbs_g": float(meal_row["carbs"] or 0),
        "water_ml": water,
        "steps": activity.steps if activity else 0,
        "workout_minutes": activity.workout_minutes if activity else 0,
        "workouts": workouts,
        "sleep_hours": float(sleep.duration_hours) if sleep else 0,
        "meals": meals,
        "has_any": bool(meal_row["calories"] or water or activity or sleep or workouts),
    }


def score_for(metrics: dict, targets: dict) -> int:
    checks = 0
    calories = metrics["calories"]
    if calories and 0.8 * targets["calories"] <= calories <= 1.1 * targets["calories"]:
        checks += 1
    if targets["water_ml"] and metrics["water_ml"] >= 0.9 * targets["water_ml"]:
        checks += 1
    if metrics["steps"] >= 5000:
        checks += 1
    if metrics["sleep_hours"] >= targets["sleep_hours_min"]:
        checks += 1
    return round(checks / 4 * 100)


def streak(user, today: date | None = None, lookback: int = 120) -> dict:
    """Ketma-ket qayd etilgan kunlar soni (bugun hali bo‘sh bo‘lsa — kechadan)."""
    today = today or timezone.localdate()
    start = today - timedelta(days=lookback - 1)

    active_days = set()
    for model, field in (
        (MealEntry, "date"),
        (WaterLog, "date"),
        (ActivityLog, "date"),
        (SleepLog, "date"),
    ):
        active_days.update(
            model.objects.filter(user=user, **{f"{field}__range": (start, today)})
            .values_list(field, flat=True)
            .distinct()
        )
    active_days.update(
        WorkoutSession.objects.filter(
            user=user, completed=True, started_at__date__range=(start, today)
        ).values_list("started_at__date", flat=True)
    )

    current = 0
    cursor = today
    if cursor not in active_days:
        cursor -= timedelta(days=1)
    while cursor >= start and cursor in active_days:
        current += 1
        cursor -= timedelta(days=1)

    best = 0
    run = 0
    for offset in range(lookback):
        day = start + timedelta(days=offset)
        if day in active_days:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return {"current": current, "best": max(best, current)}


def week_overview(user, targets: dict, today: date | None = None, days: int = 7) -> list[dict]:
    today = today or timezone.localdate()
    start = today - timedelta(days=days - 1)
    rows = []
    for offset in range(days):
        day = start + timedelta(days=offset)
        metrics = day_metrics(user, day)
        rows.append(
            {
                "date": day.isoformat(),
                "label": WEEKDAY_LABELS[day.weekday()],
                "day_number": day.day,
                "is_today": day == today,
                "calories": metrics["calories"],
                "water_ml": metrics["water_ml"],
                "steps": metrics["steps"],
                "sleep_hours": metrics["sleep_hours"],
                "meals": metrics["meals"],
                "score": score_for(metrics, targets),
            }
        )
    return rows


def insight(metrics: dict, targets: dict, streak_days: int = 0, hour: int | None = None) -> dict:
    """Qisqa, halol va shaxsiy tavsiya — sun’iy statistika emas, bugungi haqiqiy ma’lumot."""
    hour = timezone.localtime().hour if hour is None else hour
    water_goal = targets["water_ml"] or 1
    water_percent = round(metrics["water_ml"] / water_goal * 100)
    calorie_percent = round(metrics["calories"] / targets["calories"] * 100) if targets["calories"] else 0

    if streak_days >= 7:
        return {
            "icon": "flame",
            "tone": "green",
            "title": f"{streak_days} kun ketma-ket!",
            "text": "Bu odat shakllanayotganini bildiradi. Bugun ham bir qadam tashlang.",
        }
    if metrics["meals"] == 0 and hour >= 11:
        return {
            "icon": "meal",
            "tone": "amber",
            "title": "Birinchi taomni qayd eting",
            "text": "Ovqatni rasmga oling — kaloriya va makroelementlar avtomatik hisoblanadi.",
        }
    if hour >= 13 and water_percent < 50:
        return {
            "icon": "water",
            "tone": "blue",
            "title": "Suvga e’tibor bering",
            "text": f"Kunlik normaning {water_percent}% ichildi. Bir stakan suv ichishdan boshlang.",
        }
    if metrics["steps"] < 3000 and hour >= 16:
        return {
            "icon": "steps",
            "tone": "amber",
            "title": "Harakat vaqti",
            "text": f"Bugun {metrics['steps']} qadam. 10 daqiqalik yurish ham farq qiladi.",
        }
    if 70 <= calorie_percent <= 110 and water_percent >= 70:
        return {
            "icon": "check",
            "tone": "green",
            "title": "Bugun juda yaxshi ketyapsiz",
            "text": "Kaloriya va suv maqsadga yaqin. Shu tempda davom eting.",
        }
    return {
        "icon": "spark",
        "tone": "green",
        "title": "Kichik qadam — katta natija",
        "text": targets.get("goal_label", "Sog‘lom turmush") + " yo‘lida bugungi rejani bajaring.",
    }
