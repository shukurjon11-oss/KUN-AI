"""Kun AI — vaqtga bog‘langan aqlli eslatmalar dvigateli.

`run_scheduler` buyrug‘i har daqiqada `send_due_reminders()` ni chaqiradi.
Har bir xabar `NotificationLog.dedupe_key` orqali himoyalangan: bir eslatma
hech qachon ikki marta yuborilmaydi.

Tamoyillar:
- barcha vaqtlar foydalanuvchi vaqt zonasida (Asia/Tashkent);
- tinch soatlarda suv/ovqat/mashq/maslahat yuborilmaydi;
- aqlli rejim: jadvaldan orqada qolinsa qo‘shimcha turtki, oldinda bo‘lsa jimlik;
- har bir xabar Mini App va tezkor tugmalar bilan keladi.
"""
from __future__ import annotations

import logging
import re
from datetime import date, datetime, time, timedelta

import httpx
from django.conf import settings
from django.utils import timezone

from accounts.models import Profile
from common.progress import day_metrics, score_for, streak, week_overview
from hydration.models import WaterLog
from meals.models import MealEntry
from nutrition.services import calculate_targets
from subscriptions.models import Subscription
from workouts.models import WorkoutSession

from .models import Broadcast, NotificationLog, ReminderSettings

logger = logging.getLogger("kunai.notifications")

WINDOW_MINUTES = 5
MEAL_SLOTS = [
    ("breakfast", "Nonushta", "🍳"),
    ("lunch", "Tushlik", "🥗"),
    ("dinner", "Kechki ovqat", "🍲"),
]

TIPS = [
    ("💧 Suvni unutmang", "Kun davomida har 1–2 soatda bir stakan suv ichish energiyani saqlaydi."),
    ("🥗 Tarelka qoidasi", "Tarelkaning yarmi sabzavot, choragi oqsil, choragi murakkab uglevod bo‘lsin."),
    ("🚶 Qisqa yurish", "Ovqatdan keyin 10 daqiqa yurish qon shakarini barqarorlashtirishga yordam beradi."),
    ("😴 Uyqu sifati", "Yotishdan 1 soat oldin ekran yorug‘ligini kamaytiring — uyqu chuqurroq bo‘ladi."),
    ("🍎 Gazak tanlovi", "Shirinlik o‘rniga olma yoki bir hovuch yong‘oq tanlang."),
    ("🧂 Tuz me’yori", "Kuniga 5 grammdan ko‘p tuz iste’mol qilmaslik qon bosimini himoya qiladi."),
    ("💪 Oqsil", "Har asosiy ovqatga oqsil manbasi qo‘shing — to‘qlik uzoqroq saqlanadi."),
    ("🧘 Nafas mashqi", "4 soniya nafas oling, 6 soniya chiqaring — stress darajasi pasayadi."),
    ("🥤 Shirin ichimliklar", "Bir stakan gazli ichimlikda 6–7 choy qoshiq shakar bo‘lishi mumkin."),
    ("🏋️ Kuch mashqi", "Haftada 2 marta kuch mashqi mushak massasini saqlashga yordam beradi."),
    ("🌞 Quyosh nuri", "Kuniga 15 daqiqa quyosh nuri D vitamini va kayfiyat uchun foydali."),
    ("🍽 Sekin ovqatlanish", "Har luqmada sanash — to‘liqlik signali 20 daqiqada yetib keladi."),
    ("📏 Porsiya", "Uy sharoitida tayyorlangan taomni 100–150 gramm porsiyalab torting."),
    ("📵 Ovqat va ekran", "Ovqat paytida telefonni chetga qo‘ying — ortiqcha yeyish kamayadi."),
    ("🦵 Harakat tanaffusi", "Har 45 daqiqa o‘tirishdan keyin 2 daqiqa turib yuring."),
    ("🍵 Choy va qahva", "Kechqurun kofeinni cheklang — uyquga tushish osonlashadi."),
]

GOAL_WORKOUT = {
    "lose": "Bugun 30 daqiqa tez yurish yoki 20 daqiqa kardio yetarli.",
    "gain": "Bugun kuch mashqlariga e’tibor bering — 3 ta asosiy mashq, 3 setdan.",
    "maintain": "30 daqiqa o‘rtacha faollik: yurish, suzish yoki velosiped.",
    "healthy": "20–30 daqiqa yurish va 5 daqiqa cho‘zilish — bugungi minimal me’yor.",
}


# ---------------------------------------------------------------------------
# Telegram transport
# ---------------------------------------------------------------------------
def https_app_url() -> str | None:
    url = (settings.TELEGRAM_MINI_APP_URL or "").strip()
    return url if url.startswith("https://") else None


def app_inline_row(text="📱 Kun AI ilovasini ochish"):
    url = https_app_url()
    if not url:
        return []
    return [{"text": text, "web_app": {"url": url}}]


def _plain(text: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    return (
        text.replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
        .strip()
    )


def send_telegram(telegram_id, text, with_button=True, quick_actions=None):
    """Telegramga xabar yuboradi. Qaytaradi: (ok, error)."""
    if not settings.TELEGRAM_BOT_TOKEN:
        return False, "TELEGRAM_BOT_TOKEN sozlanmagan"
    if not telegram_id:
        return False, "Telegram ID yo‘q"

    rows = [list(row) for row in (quick_actions or []) if row]
    if with_button:
        rows.extend(app_inline_row())
    payload = {
        "chat_id": telegram_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if rows:
        payload["reply_markup"] = {"inline_keyboard": rows}
    try:
        response = httpx.post(
            f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage",
            json=payload,
            timeout=15,
        )
    except httpx.HTTPError as exc:
        return False, str(exc)[:200]
    if response.status_code >= 400:
        return False, f"Telegram HTTP {response.status_code}: {response.text[:120]}"
    return True, ""


def _remember(user, kind, dedupe_key, ok, error="", title="", body=""):
    NotificationLog.objects.update_or_create(
        dedupe_key=dedupe_key,
        defaults={
            "user": user,
            "kind": kind,
            "status": NotificationLog.STATUS_SENT if ok else NotificationLog.STATUS_FAILED,
            "error": error[:300],
            "title": title[:140],
            "body": _plain(body)[:4000],
        },
    )


# ---------------------------------------------------------------------------
# Vaqt yordamchilari
# ---------------------------------------------------------------------------
def _minutes(value: time) -> int:
    return value.hour * 60 + value.minute


def _due(now_time, target_time, window=WINDOW_MINUTES) -> bool:
    diff = abs(_minutes(now_time) - _minutes(target_time))
    diff = min(diff, 24 * 60 - diff)
    return diff <= window


def next_occurrence(target: time, now: datetime) -> datetime:
    candidate = now.replace(hour=target.hour, minute=target.minute, second=0, microsecond=0)
    if candidate <= now:
        candidate += timedelta(days=1)
    return candidate


def _next_weekday(weekday: int, target: time, now: datetime) -> datetime:
    candidate = now.replace(hour=target.hour, minute=target.minute, second=0, microsecond=0)
    delta = (weekday - now.weekday()) % 7
    candidate += timedelta(days=delta)
    if candidate <= now:
        candidate += timedelta(days=7)
    return candidate


def _water_total(user, day):
    from django.db.models import Sum

    return WaterLog.objects.filter(user=user, date=day).aggregate(total=Sum("amount_ml"))["total"] or 0


def _send_once(user, kind, key, title, text, quick_actions=None, with_button=True):
    if NotificationLog.objects.filter(dedupe_key=key).exists():
        return False
    ok, error = send_telegram(user.telegram_id, text, with_button=with_button, quick_actions=quick_actions)
    _remember(user, kind, key, ok, error, title=title, body=text)
    if ok:
        ReminderSettings.objects.filter(user=user).update(last_reminder_at=timezone.now())
    else:
        logger.warning("Eslatma yuborilmadi (%s): %s", key, error)
    return ok


def _first_name(user) -> str:
    return (user.first_name or "").strip() or "do‘stim"


def _liters(ml: int) -> str:
    return f"{round(ml / 1000, 1)}".replace(".", ",")


def _hours_label(minutes: int) -> str:
    hours = round(minutes / 60, 1)
    return (str(int(hours)) if hours == int(hours) else f"{hours}").replace(".", ",")


# ---------------------------------------------------------------------------
# Rejalashtirilgan eslatmalar ro‘yxati (API uchun)
# ---------------------------------------------------------------------------
def upcoming_reminders(row: ReminderSettings, now: datetime | None = None, limit: int = 8) -> list[dict]:
    now = now or timezone.localtime()
    items: list[dict] = []

    if row.water_enabled:
        start, end = _minutes(row.water_start), _minutes(row.water_end)
        current = _minutes(now.time())
        interval = max(30, row.water_interval_minutes)
        if current < start:
            at = now.replace(hour=row.water_start.hour, minute=row.water_start.minute, second=0, microsecond=0)
        elif current > end:
            at = (now + timedelta(days=1)).replace(
                hour=row.water_start.hour, minute=row.water_start.minute, second=0, microsecond=0
            )
        else:
            slot = start + ((current - start) // interval + 1) * interval
            if slot > end:
                at = (now + timedelta(days=1)).replace(
                    hour=row.water_start.hour, minute=row.water_start.minute, second=0, microsecond=0
                )
            else:
                at = now.replace(hour=slot // 60, minute=slot % 60, second=0, microsecond=0)
        items.append(
            {
                "key": "water",
                "title": "Suv eslatmasi",
                "icon": "droplet",
                "at": at.isoformat(),
                "time": at.strftime("%H:%M"),
                "detail": f"Har {_hours_label(interval)} soatda",
            }
        )

    if row.meals_enabled:
        for key, label, emoji in MEAL_SLOTS:
            target = getattr(row, f"{key}_time")
            at = next_occurrence(target, now)
            items.append(
                {
                    "key": f"meal_{key}",
                    "title": label,
                    "icon": "meal",
                    "at": at.isoformat(),
                    "time": at.strftime("%H:%M"),
                    "detail": "Ovqatni qayd etish",
                    "emoji": emoji,
                }
            )

    if row.workout_enabled:
        at = next_occurrence(row.workout_time, now)
        items.append(
            {
                "key": "workout",
                "title": "Mashq vaqti",
                "icon": "activity",
                "at": at.isoformat(),
                "time": at.strftime("%H:%M"),
                "detail": "Har kuni",
            }
        )

    if row.sleep_enabled:
        at = next_occurrence(row.sleep_time, now)
        items.append(
            {
                "key": "sleep",
                "title": "Uyquga tayyorgarlik",
                "icon": "moon",
                "at": at.isoformat(),
                "time": at.strftime("%H:%M"),
                "detail": "Har kuni",
            }
        )

    if row.tips_enabled:
        at = next_occurrence(row.tip_time, now)
        items.append(
            {
                "key": "tip",
                "title": "Kunlik maslahat",
                "icon": "lightbulb",
                "at": at.isoformat(),
                "time": at.strftime("%H:%M"),
                "detail": "Har kuni",
            }
        )

    if row.weight_enabled:
        at = _next_weekday(row.weight_day, row.weight_time, now)
        items.append(
            {
                "key": "weight",
                "title": "Vazn o‘lchovi",
                "icon": "scale",
                "at": at.isoformat(),
                "time": at.strftime("%H:%M"),
                "detail": "Haftada bir marta",
            }
        )

    if row.daily_report_enabled:
        at = next_occurrence(row.daily_report_time, now)
        items.append(
            {
                "key": "daily",
                "title": "Kunlik hisobot",
                "icon": "report",
                "at": at.isoformat(),
                "time": at.strftime("%H:%M"),
                "detail": "Kaloriya, suv, uyqu",
            }
        )

    if row.weekly_report_enabled:
        at = _next_weekday(row.weekly_report_day, row.weekly_report_time, now)
        items.append(
            {
                "key": "weekly",
                "title": "Haftalik hisobot",
                "icon": "chart",
                "at": at.isoformat(),
                "time": at.strftime("%H:%M"),
                "detail": ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"][
                    row.weekly_report_day
                ],
            }
        )

    items.sort(key=lambda item: item["at"])
    return items[:limit]


# ---------------------------------------------------------------------------
# Hisobotlar
# ---------------------------------------------------------------------------
def send_daily_digest(user, day=None):
    day = day or timezone.localdate()
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    metrics = day_metrics(user, day)
    score = score_for(metrics, targets)
    streak_info = streak(user, day)
    remaining = max(0, targets["calories"] - metrics["calories"])
    water_percent = round(metrics["water_ml"] / targets["water_ml"] * 100) if targets["water_ml"] else 0

    text = (
        f"<b>🌙 Kun AI — kunlik hisobot</b>\n\n"
        f"{_first_name(user)}, bugungi natijangiz:\n\n"
        f"🔥 Kaloriya: <b>{metrics['calories']}</b> / {targets['calories']} kcal\n"
        f"💧 Suv: <b>{_liters(metrics['water_ml'])}</b> / {_liters(targets['water_ml'])} l ({water_percent}%)\n"
        f"👟 Qadam: <b>{metrics['steps']}</b>\n"
        f"😴 Uyqu: <b>{metrics['sleep_hours']}</b> soat\n"
        f"🏋️ Mashg‘ulot: <b>{metrics['workouts']}</b> ta\n\n"
        f"📊 Kunlik natija: <b>{score}%</b>\n"
        f"🔥 Ketma-ket kunlar: <b>{streak_info['current']}</b>\n\n"
        + (
            f"Yana {remaining} kcal qoldi. Ertaga yanada yaxshiroq bo‘ladi!"
            if remaining
            else "Bugungi kaloriya maqsadi bajarildi. Barakalla!"
        )
    )
    key = f"daily:{user.id}:{day}"
    ok, error = send_telegram(
        user.telegram_id,
        text,
        quick_actions=[[{"text": "📊 Batafsil ko‘rish", "callback_data": "status:today"}]],
    )
    _remember(user, "daily", key, ok, error, title="Kunlik hisobot", body=text)
    return ok


def send_weekly_digest(user, day=None):
    day = day or timezone.localdate()
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    rows = week_overview(user, targets, day, days=7)
    recorded = [row for row in rows if row["calories"] or row["water_ml"] or row["steps"]]
    calories = sum(row["calories"] for row in rows)
    water = sum(row["water_ml"] for row in rows)
    steps = sum(row["steps"] for row in rows)
    workouts = WorkoutSession.objects.filter(
        user=user, completed=True, started_at__date__range=(day - timedelta(days=6), day)
    ).count()
    average_score = round(sum(row["score"] for row in rows) / 7)

    text = (
        "<b>📈 Kun AI — haftalik hisobot</b>\n\n"
        f"{day - timedelta(days=6)} — {day}\n\n"
        f"📅 Qayd etilgan kunlar: <b>{len(recorded)} / 7</b>\n"
        f"🔥 Jami kaloriya: <b>{calories}</b> kcal\n"
        f"💧 Jami suv: <b>{_liters(water)}</b> litr\n"
        f"👟 Jami qadam: <b>{steps}</b>\n"
        f"🏋️ Mashg‘ulotlar: <b>{workouts}</b> ta\n"
        f"📊 O‘rtacha natija: <b>{average_score}%</b>\n\n"
        "Keyingi haftada maqsadlaringizga yana bir qadam yaqinlashamiz!"
    )
    key = f"weekly:{user.id}:{day}"
    ok, error = send_telegram(
        user.telegram_id,
        text,
        quick_actions=[[{"text": "📊 Haftalik grafik", "callback_data": "status:week"}]],
    )
    _remember(user, "weekly", key, ok, error, title="Haftalik hisobot", body=text)
    return ok


def send_welcome(user):
    if not user.telegram_id:
        return False
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    text = (
        f"<b>Xush kelibsiz, {_first_name(user)}!</b> 🎉\n\n"
        "Kun AI endi sizning kun tartibingizni biladi va o‘z vaqtida eslatadi:\n\n"
        f"💧 Suv — kunlik {_liters(targets['water_ml'])} litr\n"
        f"🍽 Nonushta, tushlik, kechki ovqat\n"
        "🏋️ Mashq va uyqu\n"
        "📊 Har kuni 21:30 da hisobot\n\n"
        "Barcha vaqtlarni o‘zingizga moslab <b>Eslatmalar</b> bo‘limidan o‘zgartirishingiz mumkin."
    )
    return send_telegram(
        user.telegram_id,
        text,
        quick_actions=[[{"text": "🔔 Eslatmalarni sozlash", "callback_data": "rem:menu"}]],
    )[0]


# ---------------------------------------------------------------------------
# Asosiy dvigatel
# ---------------------------------------------------------------------------
def _water_key(row, now, start, interval):
    current = _minutes(now.time())
    slot = start + max(0, (current - start) // interval) * interval
    return f"water:{row.user_id}:{now.date()}:{slot // 60:02d}:{slot % 60:02d}"


def _send_due_for_user(row: ReminderSettings, now: datetime, counters: dict):
    user = row.user
    now_time = now.time()
    day = now.date()
    profile = getattr(user, "profile", None)
    targets = calculate_targets(profile) if profile else None
    cache = {}

    def metrics_now():
        """Kunlik ko‘rsatkichlar faqat kerak bo‘lganda o‘qiladi (har daqiqada emas)."""
        if "value" not in cache:
            cache["value"] = day_metrics(user, day)
        return cache["value"]

    quiet = row.in_quiet_hours(now_time)
    snoozed = row.is_snoozed(now)

    # ---- Suv -------------------------------------------------------------
    if row.water_enabled and not quiet and not snoozed:
        start, end = _minutes(row.water_start), _minutes(row.water_end)
        current = _minutes(now_time)
        goal = targets["water_ml"] if targets else 2000
        total = metrics_now()["water_ml"]
        interval = max(30, row.water_interval_minutes)

        if start <= current <= end and total < goal:
            last = (
                NotificationLog.objects.filter(user=user, kind="water")
                .order_by("-sent_at")
                .first()
            )
            enough_gap = not last or (now - last.sent_at).total_seconds() >= interval * 60 * 0.85
            span = max(1, end - start)
            expected = goal * min(1.0, max(0, current - start) / span)
            behind = total + 200 < expected
            first_of_day = last is None or timezone.localtime(last.sent_at).date() != day

            if enough_gap and (row.smart_enabled is False or behind or first_of_day):
                remaining = max(0, goal - total)
                glass = 250 if remaining >= 250 else remaining
                pace_note = (
                    f"\nJadvaldan taxminan {round((expected - total) / 50) * 50} ml orqada qoldingiz."
                    if behind
                    else ""
                )
                text = (
                    "<b>💧 Suv ichish vaqti</b>\n\n"
                    f"{_first_name(user)}, bugun {_liters(total)} / {_liters(goal)} litr ichdingiz."
                    f"{pace_note}\n"
                    f"Yana {_liters(remaining)} litr qoldi. Bir stakan — {glass} ml."
                )
                key = _water_key(row, now, start, interval)
                if _send_once(
                    user,
                    "water",
                    key,
                    "Suv ichish vaqti",
                    text,
                    quick_actions=[
                        [
                            {"text": "💧 250 ml ichdim", "callback_data": "water:add:250"},
                            {"text": "🥤 500 ml", "callback_data": "water:add:500"},
                        ]
                    ],
                ):
                    counters["water"] += 1

    # ---- Ovqatlanish -----------------------------------------------------
    if row.meals_enabled and not quiet and not snoozed:
        for meal_key, label, emoji in MEAL_SLOTS:
            if not _due(now_time, getattr(row, f"{meal_key}_time")):
                continue
            if MealEntry.objects.filter(user=user, date=day, meal_type=meal_key).exists():
                continue
            remaining = targets["calories"] - metrics_now()["calories"] if targets else None
            tail = f"\nBugun yana {remaining} kcal qoldi." if remaining and remaining > 0 else ""
            text = (
                f"<b>{emoji} {label} vaqti</b>\n\n"
                f"{_first_name(user)}, {label.lower()}ni qayd etishni unutmang — "
                "rasmga oling, kaloriya avtomatik hisoblanadi."
                f"{tail}"
            )
            key = f"meal:{user.id}:{day}:{meal_key}"
            if _send_once(
                user,
                "meal",
                key,
                f"{label} vaqti",
                text,
                quick_actions=[[{"text": "📷 Ovqatni suratga olish", "callback_data": "app:open"}]],
            ):
                counters["meals"] += 1

    # ---- Mashq -----------------------------------------------------------
    if row.workout_enabled and not quiet and not snoozed and _due(now_time, row.workout_time):
        done = WorkoutSession.objects.filter(user=user, completed=True, started_at__date=day).exists()
        if not done:
            goal = targets["goal"] if targets else "healthy"
            text = (
                "<b>🏋️ Mashq vaqti</b>\n\n"
                f"{_first_name(user)}, bugun hali mashg‘ulot qayd etilmagan.\n"
                f"{GOAL_WORKOUT.get(goal, GOAL_WORKOUT['healthy'])}\n\n"
                "10 daqiqa ham hisobga olinadi — asosiysi boshlash."
            )
            key = f"workout:{user.id}:{day}"
            if _send_once(
                user,
                "workout",
                key,
                "Mashq vaqti",
                text,
                quick_actions=[[{"text": "🏋️ Mashqlarni ochish", "callback_data": "app:open"}]],
            ):
                counters["workout"] += 1

    # ---- Uyqu ------------------------------------------------------------
    if row.sleep_enabled and not snoozed and _due(now_time, row.sleep_time, window=10):
        min_h = targets["sleep_hours_min"] if targets else 7
        max_h = targets["sleep_hours_max"] if targets else 9
        text = (
            "<b>🌙 Uyquga tayyorlanish vaqti</b>\n\n"
            f"{_first_name(user)}, ertaga yaxshi kun uchun bugun yaxshi uxlang.\n"
            f"Tavsiya: <b>{min_h}–{max_h} soat</b>.\n\n"
            "• Ekran yorug‘ligini kamaytiring\n"
            "• Xonani salqin va qorong‘i qiling\n"
            "• Kofein va og‘ir ovqatdan saqlaning"
        )
        key = f"sleep:{user.id}:{day}"
        if _send_once(user, "sleep", key, "Uyqu vaqti", text):
            counters["sleep"] += 1

    # ---- Kunlik maslahat -------------------------------------------------
    if row.tips_enabled and not quiet and not snoozed and _due(now_time, row.tip_time, window=10):
        title, body = TIPS[day.toordinal() % len(TIPS)]
        text = f"<b>{title}</b>\n\n{body}"
        key = f"tip:{user.id}:{day}"
        if _send_once(user, "tip", key, "Kunlik maslahat", text):
            counters["tips"] += 1

    # ---- Vazn o‘lchovi ---------------------------------------------------
    if (
        row.weight_enabled
        and not quiet
        and not snoozed
        and now.weekday() == row.weight_day
        and _due(now_time, row.weight_time, window=10)
    ):
        from accounts.models import WeightEntry

        if not WeightEntry.objects.filter(user=user, measured_at=day).exists():
            text = (
                "<b>⚖️ Haftalik vazn o‘lchovi</b>\n\n"
                "Ertalab och qoringa, bir xil sharoitda o‘lchov qiling.\n"
                "Vaznni botga <code>/vazn 82.5</code> ko‘rinishida yuborishingiz mumkin."
            )
            key = f"weight:{user.id}:{day}"
            if _send_once(user, "weight", key, "Vazn o‘lchovi", text):
                counters["weight"] += 1

    # ---- Kunlik hisobot --------------------------------------------------
    if row.daily_report_enabled and not snoozed and _due(now_time, row.daily_report_time, window=10):
        key = f"daily:{user.id}:{day}"
        if not NotificationLog.objects.filter(dedupe_key=key).exists():
            if send_daily_digest(user, day):
                counters["daily"] += 1

    # ---- Haftalik hisobot -----------------------------------------------
    if (
        row.weekly_report_enabled
        and not snoozed
        and now.weekday() == row.weekly_report_day
        and _due(now_time, row.weekly_report_time, window=10)
    ):
        key = f"weekly:{user.id}:{day}"
        if not NotificationLog.objects.filter(dedupe_key=key).exists():
            if send_weekly_digest(user, day):
                counters["weekly"] += 1


def send_due_reminders(now: datetime | None = None) -> dict:
    now = timezone.localtime(now) if now else timezone.localtime()
    counters = {
        "water": 0,
        "meals": 0,
        "workout": 0,
        "sleep": 0,
        "tips": 0,
        "weight": 0,
        "daily": 0,
        "weekly": 0,
    }
    from accounts.models import User

    # Har bir Telegram foydalanuvchisi uchun sozlama mavjudligini kafolatlaymiz:
    # Mini App orqali birinchi marta kirgan odam ham eslatmalarni oladi.
    users = User.objects.filter(telegram_id__isnull=False, is_blocked=False).select_related(
        "profile"
    )
    rows = []
    for user in users.iterator():
        row, _ = ReminderSettings.objects.get_or_create(user=user)
        rows.append(row)

    for row in rows:
        try:
            _send_due_for_user(row, now, counters)
        except Exception as exc:  # bitta foydalanuvchi butun jadvalni to‘xtatmasligi kerak
            logger.exception("Eslatma dvigatelida xatolik (user=%s): %s", row.user_id, exc)
    return counters


# ---------------------------------------------------------------------------
# Ommaviy xabarlar
# ---------------------------------------------------------------------------
def broadcast_targets(broadcast: Broadcast):
    from accounts.models import User

    users = User.objects.filter(telegram_id__isnull=False, is_blocked=False)
    paid_ids = Subscription.objects.filter(
        is_active=True, expires_at__gt=timezone.now()
    ).values_list("user_id", flat=True)
    if broadcast.audience == Broadcast.AUDIENCE_PAID:
        users = users.filter(id__in=paid_ids)
    elif broadcast.audience == Broadcast.AUDIENCE_FREE:
        users = users.exclude(id__in=paid_ids)
    return users


def send_broadcast(broadcast: Broadcast) -> int:
    text = f"<b>{broadcast.title}</b>\n\n{broadcast.message}"
    count = 0
    for user in broadcast_targets(broadcast):
        ok, error = send_telegram(user.telegram_id, text)
        _remember(user, "broadcast", f"broadcast:{broadcast.id}:{user.id}", ok, error, title=broadcast.title, body=text)
        if ok:
            count += 1
    broadcast.recipients_count = count
    broadcast.sent_at = timezone.now()
    broadcast.save(update_fields=["recipients_count", "sent_at"])
    return count
