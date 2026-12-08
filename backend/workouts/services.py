from accounts.models import Profile

from .models import Exercise

LEVEL_BY_ACTIVITY = {
    "sedentary": "beginner",
    "light": "beginner",
    "moderate": "intermediate",
    "active": "advanced",
    "very_active": "advanced",
}

PLAN_TEMPLATES = [
    {
        "key": "full_body",
        "title": "Full Body",
        "subtitle": "Umumiy tana kuchini oshirish",
        "duration_min": 30,
        "image": "assets/images/workout.jpg",
        "categories": ["full_body", "legs", "chest", "abs"],
    },
    {
        "key": "cardio",
        "title": "Kardio va yengil mashqlar",
        "subtitle": "Yurak va nafas tizimi uchun",
        "duration_min": 20,
        "image": "assets/images/exercise-cardio.jpg",
        "categories": ["cardio", "abs"],
    },
    {
        "key": "strength",
        "title": "Kuch mashqlari",
        "subtitle": "Mushak massasini qo‘llab-quvvatlash",
        "duration_min": 25,
        "image": "assets/images/exercise-chest.jpg",
        "categories": ["chest", "back", "arms", "shoulders"],
    },
]


def recommended_level(profile: Profile) -> str:
    return LEVEL_BY_ACTIVITY.get(profile.activity_level, "beginner")


def _levels_for(level: str) -> list:
    if level == "beginner":
        return ["beginner"]
    if level == "intermediate":
        return ["beginner", "intermediate"]
    return ["beginner", "intermediate", "advanced"]


def build_programs(profile: Profile, audience: str = "all") -> dict:
    level = recommended_level(profile)
    levels = _levels_for(level)
    exercises = Exercise.objects.filter(is_active=True, level__in=levels)
    if audience in ("male", "female"):
        exercises = exercises.filter(audience__in=["all", audience])
    else:
        audience = "all"

    templates = list(PLAN_TEMPLATES)
    if profile.goal == "lose":
        templates.sort(key=lambda item: 0 if item["key"] == "cardio" else 1)
    elif profile.goal == "gain":
        templates.sort(key=lambda item: 0 if item["key"] == "strength" else 1)

    programs = []
    for template in templates:
        items = [
            _serialize_exercise(exercise)
            for exercise in exercises.filter(category__in=template["categories"])[:5]
        ]
        if not items:
            continue
        programs.append(
            {
                "key": template["key"],
                "title": template["title"],
                "subtitle": template["subtitle"],
                "duration_min": template["duration_min"],
                "image": template["image"],
                "exercises": items,
            }
        )

    safety = None
    if profile.has_injury or profile.has_medical_condition or profile.is_pregnant:
        safety = (
            "Jarohat, homiladorlik yoki tibbiy holat mavjudligi sabab og‘ir mashqlarni "
            "shifokor bilan kelishib bajaring. Og‘riq sezsangiz darhol to‘xtang."
        )

    return {
        "level": level,
        "goal": profile.goal,
        "audience": audience,
        "programs": programs,
        "safety_notice": safety,
    }


def _serialize_exercise(exercise: Exercise) -> dict:
    return {
        "id": exercise.id,
        "name": exercise.name_uz,
        "category": exercise.category,
        "category_label": exercise.get_category_display(),
        "level": exercise.level,
        "level_label": exercise.get_level_display(),
        "sets": exercise.sets,
        "reps": exercise.reps,
        "rest_seconds": exercise.rest_seconds,
        "duration_min": exercise.duration_min,
        "instructions": exercise.instructions,
        "image": exercise.image,
        "audience": exercise.audience,
    }
