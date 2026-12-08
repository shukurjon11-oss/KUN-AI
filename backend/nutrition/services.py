"""Nutrition and lifestyle algorithms used by free users (no AI required).

Targets follow Mifflin-St Jeor for BMR and standard macronutrient splits.
All values are estimates, not medical advice.
"""
from __future__ import annotations

from datetime import datetime

from django.utils import timezone

ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}

ACTIVITY_LABELS = {
    "sedentary": "Kam harakat",
    "light": "Yengil faollik",
    "moderate": "O‘rtacha faollik",
    "active": "Faol",
    "very_active": "Juda faol",
}

GOAL_LABELS = {
    "lose": "Ozish",
    "maintain": "Vaznni saqlash",
    "gain": "Vazn olish",
    "healthy": "Umumiy sog‘lom turmush tarzi",
}

ACTIVITY_BONUS_ML = {
    "sedentary": 0,
    "light": 200,
    "moderate": 400,
    "active": 600,
    "very_active": 800,
}


def _float(value, default: float) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _round_to(value: float, step: int) -> int:
    return int(round(value / step) * step)


def bmi_label(bmi: float | None) -> str:
    if bmi is None:
        return "Ma’lumot yo‘q"
    if bmi < 18.5:
        return "Kam vazn"
    if bmi < 25:
        return "Me’yorda"
    if bmi < 30:
        return "Ortiqcha vazn"
    return "Semizlik"


def calculate_targets(profile) -> dict:
    """Returns personalized daily targets. Works with partial profiles."""
    age = int(profile.age or 30)
    is_male = (profile.gender or "male") == "male"
    height = _float(profile.height_cm, 170)
    weight = _float(profile.current_weight_kg, 70)
    activity = profile.activity_level if profile.activity_level in ACTIVITY_FACTORS else "light"
    goal = profile.goal if profile.goal in GOAL_LABELS else "healthy"
    factor = ACTIVITY_FACTORS[activity]

    bmr = 10 * weight + 6.25 * height - 5 * age + (5 if is_male else -161)
    bmr = max(bmr, 900)
    tdee = bmr * factor

    adjustments = {"lose": 0.80, "maintain": 1.0, "gain": 1.12, "healthy": 1.0}
    minimum = 1500 if is_male else 1200
    if age < 18:
        minimum = 1600
    calories = max(minimum, _round_to(tdee * adjustments[goal], 10))

    protein_factor = {"lose": 1.8, "gain": 1.8, "maintain": 1.4, "healthy": 1.3}[goal]
    protein = round(min(weight * protein_factor, (calories * 0.35) / 4))
    fat = max(round(weight * 0.6), round(calories * 0.27 / 9))
    carbs = max(50, round((calories - protein * 4 - fat * 9) / 4))

    water = weight * 30 + ACTIVITY_BONUS_ML[activity]
    if age >= 60:
        water *= 0.9
    if getattr(profile, "is_pregnant", False):
        water += 300
    water = max(1500, min(4500, _round_to(water, 50)))

    if age < 18:
        sleep_min, sleep_max = 8, 10
    elif age <= 64:
        sleep_min, sleep_max = 7, 9
    else:
        sleep_min, sleep_max = 7, 8

    bmi_value = round(weight / ((height / 100) ** 2), 1) if height else None

    return {
        "bmr": round(bmr),
        "tdee": round(tdee),
        "calories": calories,
        "protein_g": protein,
        "fat_g": fat,
        "carbs_g": carbs,
        "water_ml": water,
        "sleep_hours_min": sleep_min,
        "sleep_hours_max": sleep_max,
        "bmi": bmi_value,
        "bmi_label": bmi_label(bmi_value),
        "activity_level": activity,
        "activity_label": ACTIVITY_LABELS[activity],
        "goal": goal,
        "goal_label": GOAL_LABELS[goal],
        "is_estimate": True,
    }


def meal_distribution(calories: int) -> dict:
    return {
        "breakfast": _round_to(calories * 0.25, 10),
        "lunch": _round_to(calories * 0.35, 10),
        "dinner": _round_to(calories * 0.30, 10),
        "snack": _round_to(calories * 0.10, 10),
    }


def _greeting() -> str:
    hour = timezone.localtime().hour
    if hour < 12:
        return "Xayrli tong!"
    if hour < 18:
        return "Xayrli kun!"
    return "Xayrli kech!"


def _workout_text(activity: str) -> str:
    return {
        "sedentary": "15–20 daqiqalik yengil yurishdan boshlang.",
        "light": "20 daqiqa yurish yoki taxminan 4 km yo‘l bosib o‘tish.",
        "moderate": "30 daqiqalik o‘rtacha mashq: tez yurish, suzish yoki velosiped.",
        "active": "45 daqiqalik mashq: kuch va kardio mashqlarini uyg‘unlashtiring.",
        "very_active": "60 daqiqa mashq qiling va kamida 8 000 qadam tashlang.",
    }.get(activity, "Imkoniyatingizga mos 20 daqiqalik yurish.")


def daily_plan(profile, targets: dict | None = None) -> dict:
    """Personal plan built from the profile — the free (no AI) experience."""
    targets = targets or calculate_targets(profile)
    goal = targets["goal"]
    activity = targets["activity_level"]
    age = int(profile.age or 30)
    water_l = round(targets["water_ml"] / 1000, 1)

    if profile.has_medical_condition or profile.is_pregnant or profile.has_injury:
        safety = (
            "Sizda tibbiy holat, homiladorlik yoki jarohat qayd etilgan. "
            "Har qanday parhez va mashq rejasini shifokor bilan kelishib boshlang."
        )
    elif age < 18:
        safety = (
            "Voyaga yetmagan foydalanuvchilar uchun qat’iy kaloriya cheklovi tavsiya etilmaydi. "
            "Ota-ona yoki shifokor nazorati muhim."
        )
    else:
        safety = None

    breakfast = {
        "lose": "Tuxum, ko‘k sabzavot va butun don non — kam kaloriyali, to‘yimli nonushta.",
        "maintain": "Tuxum, sabzavot va butun don mahsulotlari.",
        "gain": "Suli bo‘tqasi, tuxum va yong‘oq — energiya uchun to‘liq nonushta.",
        "healthy": "Tuxum, sabzavot va butun don mahsulotlari.",
    }[goal]

    tip_by_goal = {
        "lose": "Kunlik kaloriya maqsadidan oshmaslik uchun shirin ichimliklarni suv bilan almashtiring.",
        "maintain": "Muntazam ovqatlanish vaqti vaznni bir xilda saqlashga yordam beradi.",
        "gain": "Har asosiy ovqatga oqsil manbasini qo‘shing va kuch mashqlarini bajaring.",
        "healthy": "Bugun 1 stakan suv iching va sabzavot iste’mol qiling.",
    }

    return {
        "greeting": _greeting(),
        "items": [
            {
                "key": "breakfast",
                "icon": "sunrise",
                "title": "Nonushta",
                "text": breakfast,
            },
            {
                "key": "water",
                "icon": "droplet",
                "title": "Suv",
                "text": f"Kun davomida jami {water_l} litr suv iching.",
            },
            {
                "key": "workout",
                "icon": "activity",
                "title": "Mashq",
                "text": _workout_text(activity),
            },
            {
                "key": "sleep",
                "icon": "moon",
                "title": "Uyqu",
                "text": (
                    f"Bugun 22:30 da uxlashga harakat qiling — "
                    f"{targets['sleep_hours_min']}–{targets['sleep_hours_max']} soat uyqu tavsiya etiladi."
                ),
            },
        ],
        "fruits": [
            {"name": "Olma", "note": "1 dona — tola manbasi"},
            {"name": "Banan", "note": "1 dona — kaliy manbasi"},
            {"name": "Apelsin", "note": "1 dona — C vitamini"},
        ],
        "vegetables": [
            {"name": "Bodring", "note": "Tushlikka salat"},
            {"name": "Pomidor", "note": "Nonushtaga"},
            {"name": "Ismaloq", "note": "Kechki ovqatga"},
        ],
        "tip": tip_by_goal[goal],
        "safety_notice": safety,
        "focus": f"Bugungi maqsad: {targets['calories']} kcal va {water_l} litr suv.",
        "meal_plan": meal_distribution(targets["calories"]),
    }


def energy_needed_now(now: datetime | None = None) -> dict:
    """Small helper used by tests and reports."""
    now = now or timezone.localtime()
    return {"hour": now.hour, "greeting": _greeting()}
