from django.db.models import Sum
from django.utils import timezone

from accounts.models import Profile
from hydration.models import WaterLog
from meals.services import day_summary
from nutrition.services import calculate_targets
from sleep.models import SleepLog
from workouts.models import ActivityLog

SYSTEM_PROMPT = """Sen Kun AI platformasining shaxsiy sog‘lom turmush yordamchisisan.
Faqat o‘zbek tilida javob ber. Foydalanuvchi O‘zbekistonda yashaydi.

Vazifang:
- Foydalanuvchining profili va bugungi ma’lumotlariga tayanib amaliy maslahat ber.
- Ovqatlanish, suv, harakat va uyqu bo‘yicha aniq, qisqa tavsiya ber.
- Tibbiy tashxis qo‘yma, dori yozma, laboratoriya natijasini talqin qilma.
- Shifokor o‘rnini bosmasligingni eslatib qo‘y, zarur bo‘lsa shifokorga yubor.
- Javob 2-4 jumladan oshmasin, ro‘yxat kerak bo‘lsa qisqa punktlar ishlat.

Muhim: foydalanuvchi ma’lumotlari kontekst sifatida beriladi, ularni boshqalarga oshkor qilma.
"""


def build_context(user) -> str:
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    summary = day_summary(user, timezone.localdate())
    water = (
        WaterLog.objects.filter(user=user, date=timezone.localdate())
        .aggregate(total=Sum("amount_ml"))["total"]
        or 0
    )
    activity = ActivityLog.objects.filter(user=user, date=timezone.localdate()).first()
    sleep = SleepLog.objects.filter(user=user).order_by("-date").first()

    return (
        f"Bugungi sana: {timezone.localdate()}\n"
        f"Profil: yosh {profile.age or 'noma’lum'}, jins {profile.get_gender_display() or 'noma’lum'}, "
        f"bo‘y {profile.height_cm or '—'} sm, vazn {profile.current_weight_kg or '—'} kg, "
        f"maqsad {profile.get_goal_display()}, faollik {profile.get_activity_level_display()}.\n"
        f"Kunlik maqsad: {targets['calories']} kcal, oqsil {targets['protein_g']} g, "
        f"yog‘ {targets['fat_g']} g, uglevod {targets['carbs_g']} g, suv {targets['water_ml']} ml.\n"
        f"Bugun iste’mol qilingan: {summary['totals']['calories']} kcal "
        f"(oqsil {summary['totals']['protein_g']} g, yog‘ {summary['totals']['fat_g']} g, "
        f"uglevod {summary['totals']['carbs_g']} g).\n"
        f"Bugun ichilgan suv: {water} ml. Qadamlar: {activity.steps if activity else 0}. "
        f"Oxirgi uyqu: {sleep.duration_hours if sleep else '—'} soat.\n"
        f"Tibbiy cheklovlar: {profile.health_notes or 'yo‘q'}. "
        f"Homiladorlik: {'ha' if profile.is_pregnant else 'yo‘q'}, "
        f"jarohat: {'ha' if profile.has_injury else 'yo‘q'}."
    )
