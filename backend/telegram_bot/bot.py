"""Kun AI Telegram bot (aiogram 3).

Imkoniyatlar:
- ro‘yxatdan o‘tish: /start → telefon → ism → familiya → tasdiqlash;
- bugungi holat, suv qo‘shish, vazn qayd etish;
- eslatmalarni botning o‘zidan yoqish/o‘chirish va 1 soatga jim turish;
- Mini App tugmasi (HTTPS manzil sozlangan bo‘lsa).

Barcha matnlar o‘zbek tilida.
"""
import logging

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from asgiref.sync import sync_to_async
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger("kunai.bot")
router = Router()

REMINDER_TOGGLES = [
    ("water_enabled", "💧 Suv"),
    ("meals_enabled", "🍽 Ovqatlanish"),
    ("workout_enabled", "🏋️ Mashq"),
    ("sleep_enabled", "🌙 Uyqu"),
    ("tips_enabled", "💡 Maslahat"),
    ("daily_report_enabled", "📊 Kunlik hisobot"),
    ("weekly_report_enabled", "📈 Haftalik hisobot"),
    ("weight_enabled", "⚖️ Vazn o‘lchovi"),
    ("smart_enabled", "🧠 Aqlli rejim"),
]


class Registration(StatesGroup):
    waiting_contact = State()
    waiting_name = State()
    waiting_last_name = State()
    waiting_confirm = State()


WELCOME = (
    "Assalomu alaykum! 👋\n\n"
    "<b>Kun AI</b> — o‘zbek tilida ishlaydigan sog‘lom turmush yordamchisi.\n\n"
    "Men sizning kun tartibingizni bilaman va suv, ovqat, mashq, uyqu hamda "
    "hisobotlar bo‘yicha o‘z vaqtida eslatib turaman.\n\n"
    "Boshlash uchun ro‘yxatdan o‘ting."
)

PHONE_PROMPT = (
    "Telefon raqamingizni Telegram orqali ulashing — bu akkauntingizni himoyalash uchun kerak."
)

REGISTERED = (
    "<b>Kun AI — sog‘lom hayot sari birinchi qadamingiz!</b>\n\n"
    "Endi Mini App'ni ochib, maqsadlaringizni belgilang."
)


# ---------------------------------------------------------------------------
# Sync yordamchilar (Django ORM)
# ---------------------------------------------------------------------------
@sync_to_async
def get_account(telegram_id: int):
    from accounts.models import User

    return User.objects.filter(telegram_id=telegram_id).select_related("profile").first()


@sync_to_async
def save_account(telegram_id: int, first_name: str, last_name: str, phone: str):
    from accounts.models import Profile, User
    from notifications.models import ReminderSettings

    user, created = User.objects.get_or_create(
        telegram_id=telegram_id,
        defaults={"username": f"tg{telegram_id}", "first_name": first_name, "last_name": last_name},
    )
    user.first_name = first_name
    user.last_name = last_name
    user.phone = phone
    if not user.username or user.username.startswith("tg"):
        user.username = f"tg{telegram_id}"
    user.set_unusable_password()
    user.save()
    Profile.objects.get_or_create(user=user)
    ReminderSettings.objects.get_or_create(user=user)
    return user


@sync_to_async
def ensure_reminders(user):
    from notifications.models import ReminderSettings

    row, _ = ReminderSettings.objects.get_or_create(user=user)
    return row


@sync_to_async
def toggle_reminder(user, field: str) -> bool:
    from notifications.models import ReminderSettings

    row, _ = ReminderSettings.objects.get_or_create(user=user)
    if not hasattr(row, field):
        return False
    value = not getattr(row, field)
    setattr(row, field, value)
    row.save(update_fields=[field, "updated_at"])
    return value


@sync_to_async
def snooze_reminders(user, minutes: int):
    from datetime import timedelta

    from notifications.models import ReminderSettings

    row, _ = ReminderSettings.objects.get_or_create(user=user)
    row.snooze_until = timezone.now() + timedelta(minutes=minutes)
    row.snooze_kind = "all"
    row.save(update_fields=["snooze_until", "snooze_kind", "updated_at"])
    return row.snooze_until


@sync_to_async
def reminder_snapshot(user):
    from notifications.services import upcoming_reminders

    row = ensure_reminders_sync(user)
    timeline = upcoming_reminders(row, limit=3)
    return row, timeline


def ensure_reminders_sync(user):
    from notifications.models import ReminderSettings

    row, _ = ReminderSettings.objects.get_or_create(user=user)
    return row


@sync_to_async
def add_water(telegram_id: int, amount: int):
    from accounts.models import Profile
    from hydration.models import WaterLog
    from nutrition.services import calculate_targets
    from django.db.models import Sum
    from accounts.models import User

    user = User.objects.filter(telegram_id=telegram_id).first()
    if not user:
        return None
    WaterLog.objects.create(user=user, amount_ml=amount)
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    today = timezone.localdate()
    total = WaterLog.objects.filter(user=user, date=today).aggregate(total=Sum("amount_ml"))["total"] or 0
    return {
        "total": total,
        "goal": targets["water_ml"],
        "percent": min(100, round(total / targets["water_ml"] * 100)) if targets["water_ml"] else 0,
    }


@sync_to_async
def add_weight(telegram_id: int, weight: float):
    from accounts.models import Profile, User, WeightEntry

    user = User.objects.filter(telegram_id=telegram_id).first()
    if not user:
        return None
    today = timezone.localdate()
    WeightEntry.objects.update_or_create(
        user=user, measured_at=today, defaults={"weight_kg": weight}
    )
    profile, _ = Profile.objects.get_or_create(user=user)
    profile.current_weight_kg = weight
    profile.save(update_fields=["current_weight_kg", "updated_at"])
    return {
        "weight": float(weight),
        "target": float(profile.target_weight_kg) if profile.target_weight_kg else None,
        "bmi": profile.bmi,
    }


@sync_to_async
def today_status(telegram_id: int):
    from accounts.models import Profile, User
    from common.progress import day_metrics, score_for, streak
    from nutrition.services import calculate_targets
    from subscriptions.services import plan_snapshot
    from notifications.services import upcoming_reminders

    user = User.objects.filter(telegram_id=telegram_id).select_related("profile").first()
    if not user:
        return None
    profile, _ = Profile.objects.get_or_create(user=user)
    targets = calculate_targets(profile)
    today = timezone.localdate()
    metrics = day_metrics(user, today)
    week = streak(user, today)
    reminders = ensure_reminders_sync(user)
    snapshot = plan_snapshot(user)
    next_items = upcoming_reminders(reminders, limit=1)

    return {
        "name": user.first_name or "do‘stim",
        "metrics": metrics,
        "targets": targets,
        "score": score_for(metrics, targets),
        "streak": week,
        "plan": snapshot.get("plan", {}).get("name", "Free"),
        "next": next_items[0] if next_items else None,
    }


# ---------------------------------------------------------------------------
# Klaviaturalar
# ---------------------------------------------------------------------------
def app_url() -> str:
    return (settings.TELEGRAM_MINI_APP_URL or "").strip()


def app_is_public() -> bool:
    return app_url().startswith("https://")


def main_keyboard() -> ReplyKeyboardMarkup:
    rows = []
    if app_is_public():
        from aiogram.types import WebAppInfo

        rows.append([KeyboardButton(text="📱 Kun AI ilovasini ochish", web_app=WebAppInfo(url=app_url()))])
    else:
        rows.append([KeyboardButton(text="📱 Ilova havolasi")])
    rows.append([KeyboardButton(text="📊 Bugungi holat"), KeyboardButton(text="🔔 Eslatmalar")])
    rows.append([KeyboardButton(text="💧 Suv ichdim"), KeyboardButton(text="⚖️ Vazn")])
    rows.append([KeyboardButton(text="ℹ️ Yordam")])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def contact_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Telefon raqamni ulashish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def inline_app() -> InlineKeyboardMarkup:
    if app_is_public():
        from aiogram.types import WebAppInfo

        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📱 Kun AI ilovasini ochish", web_app=WebAppInfo(url=app_url()))]
            ]
        )
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="📱 Ilova havolasi", callback_data="app:open")]]
    )


def confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ To‘g‘ri", callback_data="reg:confirm"),
                InlineKeyboardButton(text="✏️ O‘zgartirish", callback_data="reg:edit"),
            ]
        ]
    )


def reminders_keyboard(row) -> InlineKeyboardMarkup:
    buttons = []
    pair = []
    for field, label in REMINDER_TOGGLES:
        mark = "✅" if getattr(row, field) else "⬜"
        pair.append(InlineKeyboardButton(text=f"{mark} {label}", callback_data=f"rem:t:{field}"))
        if len(pair) == 2:
            buttons.append(pair)
            pair = []
    if pair:
        buttons.append(pair)
    buttons.append(
        [
            InlineKeyboardButton(text="🔔 Sinov", callback_data="rem:test"),
            InlineKeyboardButton(text="😴 1 soat jim", callback_data="rem:snooze:60"),
        ]
    )
    if app_is_public():
        from aiogram.types import WebAppInfo

        buttons.append(
            [InlineKeyboardButton(text="⚙️ Batafsil sozlash", web_app=WebAppInfo(url=app_url().rstrip("/") + "/reminders"))]
        )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def water_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💧 250 ml", callback_data="water:add:250"),
                InlineKeyboardButton(text="🥤 500 ml", callback_data="water:add:500"),
            ],
            [InlineKeyboardButton(text="📊 Bugungi holat", callback_data="status:today")],
        ]
    )


# ---------------------------------------------------------------------------
# Ro‘yxatdan o‘tish
# ---------------------------------------------------------------------------
@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    account = await get_account(message.from_user.id)
    if account:
        await ensure_reminders(account)
        name = account.first_name or "do‘stim"
        await message.answer(
            f"Assalomu alaykum, <b>{name}</b>! 👋\n\n"
            "Kun AI tayyor. Quyidagi menyudan foydalaning yoki Mini App'ni oching.",
            reply_markup=main_keyboard(),
        )
        return

    await message.answer(
        WELCOME,
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📝 Ro‘yxatdan o‘tish", callback_data="reg:start")]
            ]
        ),
    )


@router.callback_query(F.data == "reg:start")
async def begin_registration(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Registration.waiting_contact)
    await callback.message.answer(PHONE_PROMPT, reply_markup=contact_keyboard())
    await callback.answer()


@router.message(Registration.waiting_contact, F.contact)
async def receive_contact(message: Message, state: FSMContext):
    contact = message.contact
    if contact.user_id and contact.user_id != message.from_user.id:
        await message.answer("Iltimos, faqat o‘z telefon raqamingizni ulashing.")
        return

    await state.update_data(phone=contact.phone_number)
    await state.set_state(Registration.waiting_name)
    await message.answer(
        "Rahmat! Endi <b>ismingizni</b> kiriting:", reply_markup=ReplyKeyboardRemove()
    )


@router.message(Registration.waiting_contact)
async def contact_required(message: Message):
    await message.answer(
        "Ro‘yxatdan o‘tish uchun pastdagi tugma orqali telefon raqamingizni ulashing.",
        reply_markup=contact_keyboard(),
    )


@router.message(Registration.waiting_name, F.text)
async def receive_name(message: Message, state: FSMContext):
    name = (message.text or "").strip()
    if len(name) < 2:
        await message.answer("Ism kamida 2 ta harfdan iborat bo‘lishi kerak. Qayta kiriting.")
        return
    await state.update_data(first_name=name[:150])
    await state.set_state(Registration.waiting_last_name)
    await message.answer("Endi <b>familiyangizni</b> kiriting:")


@router.message(Registration.waiting_last_name, F.text)
async def receive_last_name(message: Message, state: FSMContext):
    last_name = (message.text or "").strip()
    if len(last_name) < 2:
        await message.answer("Familiya kamida 2 ta harfdan iborat bo‘lishi kerak. Qayta kiriting.")
        return
    await state.update_data(last_name=last_name[:150])
    data = await state.get_data()
    await state.set_state(Registration.waiting_confirm)
    await message.answer(
        "Ma’lumotlaringizni tasdiqlang:\n\n"
        f"Ism: <b>{data.get('first_name')}</b>\n"
        f"Familiya: <b>{last_name}</b>\n"
        f"Telefon: <b>{data.get('phone', '—')}</b>",
        reply_markup=confirm_keyboard(),
    )


@router.callback_query(F.data == "reg:confirm")
async def confirm_registration(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if not data.get("first_name") or not data.get("last_name"):
        await callback.answer("Ma’lumotlar to‘liq emas. Qaytadan boshlang.", show_alert=True)
        return

    await save_account(
        callback.from_user.id,
        data["first_name"],
        data["last_name"],
        data.get("phone", ""),
    )
    await state.clear()
    await callback.message.edit_text("✅ Ro‘yxatdan o‘tdingiz!\n\n" + REGISTERED)
    await callback.message.answer(
        "Ilovani ochish uchun pastdagi tugmani bosing.",
        reply_markup=main_keyboard(),
    )
    await callback.message.answer(
        "🔔 Eslatmalar sukut bo‘yicha yoqilgan: suv har 2 soatda, ovqat va mashq jadval bo‘yicha, "
        "kechqurun kunlik hisobot. Vaqtlarni o‘zingizga moslang.",
        reply_markup=reminders_keyboard(await ensure_reminders(await get_account(callback.from_user.id))),
    )
    await callback.answer("Tayyor!")


@router.callback_query(F.data == "reg:edit")
async def edit_registration(callback: CallbackQuery, state: FSMContext):
    await state.update_data(first_name="", last_name="")
    await state.set_state(Registration.waiting_name)
    await callback.message.edit_text("Ismingizni qaytadan kiriting:")
    await callback.answer()


# ---------------------------------------------------------------------------
# Holat, suv, vazn
# ---------------------------------------------------------------------------
def _status_text(status: dict) -> str:
    metrics = status["metrics"]
    targets = status["targets"]
    next_item = status["next"]
    lines = [
        f"<b>📊 Bugungi holat</b>\n",
        f"👤 {status['name']} · {status['plan']} tarif",
        f"📅 {timezone.localdate()}",
        "",
        f"🔥 Kaloriya: <b>{metrics['calories']}</b> / {targets['calories']} kcal",
        f"💧 Suv: <b>{round(metrics['water_ml'] / 1000, 1)}</b> / {round(targets['water_ml'] / 1000, 1)} l",
        f"👟 Qadam: <b>{metrics['steps']}</b>",
        f"😴 Uyqu: <b>{metrics['sleep_hours']}</b> soat",
        f"🏋️ Mashg‘ulot: <b>{metrics['workouts']}</b> ta",
        "",
        f"📊 Kunlik natija: <b>{status['score']}%</b>",
        f"🔥 Ketma-ket: <b>{status['streak']['current']}</b> kun (rekord {status['streak']['best']})",
    ]
    if next_item:
        lines += ["", f"⏰ Keyingi eslatma: <b>{next_item['time']}</b> — {next_item['title']}"]
    return "\n".join(lines)


@router.message(Command("holat"))
@router.message(F.text == "📊 Bugungi holat")
async def status_command(message: Message):
    status = await today_status(message.from_user.id)
    if not status:
        await message.answer("Avval /start buyrug‘i orqali ro‘yxatdan o‘ting.")
        return
    await message.answer(_status_text(status), reply_markup=water_keyboard())


@router.callback_query(F.data == "status:today")
async def status_callback(callback: CallbackQuery):
    status = await today_status(callback.from_user.id)
    if not status:
        await callback.answer("Avval /start orqali ro‘yxatdan o‘ting.", show_alert=True)
        return
    await callback.message.answer(_status_text(status), reply_markup=water_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("water:add:"))
async def water_callback(callback: CallbackQuery):
    try:
        amount = int(callback.data.split(":")[-1])
    except ValueError:
        await callback.answer("Miqdor noto‘g‘ri.", show_alert=True)
        return
    amount = max(50, min(2000, amount))
    result = await add_water(callback.from_user.id, amount)
    if not result:
        await callback.answer("Avval /start orqali ro‘yxatdan o‘ting.", show_alert=True)
        return
    await callback.answer(f"✅ {amount} ml qayd etildi", show_alert=False)
    await callback.message.answer(
        f"💧 <b>{amount} ml</b> qayd etildi.\n\n"
        f"Bugun: <b>{round(result['total'] / 1000, 1)}</b> / "
        f"{round(result['goal'] / 1000, 1)} litr ({result['percent']}%).\n"
        + ("Maqsad bajarildi! 🎉" if result["percent"] >= 100 else "Davom eting!"),
        reply_markup=water_keyboard(),
    )


@router.message(F.text == "💧 Suv ichdim")
@router.message(Command("suv"))
async def water_command(message: Message):
    parts = (message.text or "").split()
    amount = 250
    if len(parts) > 1:
        try:
            amount = max(50, min(2000, int(parts[1])))
        except ValueError:
            amount = 250
    result = await add_water(message.from_user.id, amount)
    if not result:
        await message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
        return
    await message.answer(
        f"💧 {amount} ml qayd etildi.\n"
        f"Bugun jami: <b>{round(result['total'] / 1000, 1)}</b> / "
        f"{round(result['goal'] / 1000, 1)} litr ({result['percent']}%).",
        reply_markup=water_keyboard(),
    )


@router.message(Command("vazn"))
@router.message(F.text == "⚖️ Vazn")
async def weight_command(message: Message):
    parts = (message.text or "").replace(",", ".").split()
    if len(parts) < 2 or message.text == "⚖️ Vazn":
        await message.answer(
            "Vazningizni shu ko‘rinishda yuboring:\n<code>/vazn 82.5</code>"
        )
        return
    try:
        weight = float(parts[1])
    except ValueError:
        await message.answer("Vazn faqat raqam bo‘lishi kerak. Masalan: <code>/vazn 82.5</code>")
        return
    if not 30 <= weight <= 300:
        await message.answer("Vazn 30 va 300 kg oralig‘ida bo‘lishi kerak.")
        return
    result = await add_weight(message.from_user.id, weight)
    if not result:
        await message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
        return
    tail = f"\nTana massasi indeksi: <b>{result['bmi']}</b>" if result["bmi"] else ""
    await message.answer(f"⚖️ Vazn saqlandi: <b>{result['weight']}</b> kg.{tail}")


# ---------------------------------------------------------------------------
# Eslatmalar
# ---------------------------------------------------------------------------
def _reminder_text(row) -> str:
    from notifications.services import upcoming_reminders

    next_items = upcoming_reminders(row, limit=3)
    lines = [
        "<b>🔔 Eslatmalar</b>\n",
        "Kerakli bo‘limni bosib yoqing yoki o‘chiring. Vaqtlarni Mini App ichida aniq sozlash mumkin.",
        "",
        f"💧 Suv: har {str(round(row.water_interval_minutes / 60, 1)).replace('.', ',')} soatda "
        f"({row.water_start.strftime('%H:%M')}–{row.water_end.strftime('%H:%M')})",
        f"🍽 Ovqat: {row.breakfast_time.strftime('%H:%M')} · {row.lunch_time.strftime('%H:%M')} · {row.dinner_time.strftime('%H:%M')}",
        f"🏋️ Mashq: {row.workout_time.strftime('%H:%M')} · 🌙 Uyqu: {row.sleep_time.strftime('%H:%M')}",
        f"📊 Hisobot: {row.daily_report_time.strftime('%H:%M')}",
    ]
    if row.quiet_hours_enabled:
        lines.append(
            f"😴 Tinch soatlar: {row.quiet_start.strftime('%H:%M')}–{row.quiet_end.strftime('%H:%M')}"
        )
    if next_items:
        lines += ["", "⏰ <b>Yaqin eslatmalar:</b>"]
        lines += [f"• {item['time']} — {item['title']}" for item in next_items]
    return "\n".join(lines)


@router.message(Command("eslatmalar"))
@router.message(F.text == "🔔 Eslatmalar")
async def reminders_command(message: Message):
    account = await get_account(message.from_user.id)
    if not account:
        await message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
        return
    row = await ensure_reminders(account)
    await message.answer(_reminder_text(row), reply_markup=reminders_keyboard(row))


@router.callback_query(F.data == "rem:menu")
async def reminders_menu(callback: CallbackQuery):
    account = await get_account(callback.from_user.id)
    if not account:
        await callback.answer("Avval /start orqali ro‘yxatdan o‘ting.", show_alert=True)
        return
    row = await ensure_reminders(account)
    try:
        await callback.message.edit_text(_reminder_text(row), reply_markup=reminders_keyboard(row))
    except TelegramAPIError:
        await callback.message.answer(_reminder_text(row), reply_markup=reminders_keyboard(row))
    await callback.answer()


@router.callback_query(F.data.startswith("rem:t:"))
async def reminder_toggle(callback: CallbackQuery):
    field = callback.data.split(":", 2)[2]
    account = await get_account(callback.from_user.id)
    if not account:
        await callback.answer("Avval /start orqali ro‘yxatdan o‘ting.", show_alert=True)
        return
    allowed = {item[0] for item in REMINDER_TOGGLES}
    if field not in allowed:
        await callback.answer("Bu sozlama mavjud emas.", show_alert=True)
        return
    value = await toggle_reminder(account, field)
    row = await ensure_reminders(account)
    try:
        await callback.message.edit_reply_markup(reply_markup=reminders_keyboard(row))
    except TelegramAPIError:
        pass
    label = dict(REMINDER_TOGGLES).get(field, field)
    await callback.answer(f"{label}: {'yoqildi' if value else 'o‘chirildi'}")


@router.callback_query(F.data == "rem:test")
async def reminder_test(callback: CallbackQuery):
    from notifications.services import send_telegram

    account = await get_account(callback.from_user.id)
    if not account:
        await callback.answer("Avval /start orqali ro‘yxatdan o‘ting.", show_alert=True)
        return
    ok, error = send_telegram(
        account.telegram_id,
        "<b>🔔 Sinov xabari</b>\n\nEslatmalar to‘g‘ri ishlayapti. "
        "Xabar aynan shu vaqtda keladi — vaqtlarni Mini App ichida o‘zgartiring.",
    )
    await callback.answer("Yuborildi ✅" if ok else f"Xatolik: {error}", show_alert=not ok)


@router.callback_query(F.data.startswith("rem:snooze:"))
async def reminder_snooze(callback: CallbackQuery):
    try:
        minutes = int(callback.data.split(":")[-1])
    except ValueError:
        minutes = 60
    account = await get_account(callback.from_user.id)
    if not account:
        await callback.answer("Avval /start orqali ro‘yxatdan o‘ting.", show_alert=True)
        return
    until = await snooze_reminders(account, minutes)
    await callback.answer(
        f"Eslatmalar {minutes} daqiqaga to‘xtatildi ({timezone.localtime(until).strftime('%H:%M')}).",
        show_alert=True,
    )


# ---------------------------------------------------------------------------
# Qo‘shimcha buyruqlar
# ---------------------------------------------------------------------------
@router.message(F.text == "📱 Ilova havolasi")
@router.callback_query(F.data == "app:open")
async def app_link(event):
    message = event.message if isinstance(event, CallbackQuery) else event
    if app_is_public():
        await message.answer("Kun AI ilovasini oching:", reply_markup=inline_app())
        if isinstance(event, CallbackQuery):
            await event.answer()
        return
    text = (
        "<b>📱 Mini App havolasi</b>\n\n"
        f"<code>{app_url()}</code>\n\n"
        "Telegram Mini App faqat HTTPS manzillarda ochiladi. Lokal ishlab chiqishda "
        "havolani brauzerda oching yoki README.md dagi HTTPS tunnel yo‘riqnomasidan foydalaning."
    )
    await message.answer(text)
    if isinstance(event, CallbackQuery):
        await event.answer()


@router.message(Command("ilova"))
async def send_app(message: Message):
    await message.answer("Kun AI ilovasini oching:", reply_markup=inline_app())


@router.message(Command("yordam"))
@router.message(F.text == "ℹ️ Yordam")
async def help_command(message: Message):
    await message.answer(
        "<b>Kun AI yordam</b>\n\n"
        "/start — bosh menyu\n"
        "/holat — bugungi ko‘rsatkichlar\n"
        "/eslatmalar — eslatmalarni boshqarish\n"
        "/suv 250 — suv qayd etish\n"
        "/vazn 82.5 — vaznni saqlash\n"
        "/ilova — Mini App'ni ochish\n"
        "/profil — akkaunt ma’lumotlari\n\n"
        "Savollar bo‘lsa, Mini App ichidagi «Maslahatlar» bo‘limiga o‘ting.",
        reply_markup=main_keyboard(),
    )


@router.message(Command("profil"))
async def profile_command(message: Message):
    account = await get_account(message.from_user.id)
    if not account:
        await message.answer("Avval /start buyrug‘i orqali ro‘yxatdan o‘ting.")
        return
    profile = getattr(account, "profile", None)
    lines = [
        "<b>Profilingiz</b>",
        f"Ism: {account.first_name or '—'}",
        f"Familiya: {account.last_name or '—'}",
        f"Telefon: {account.phone or '—'}",
    ]
    if profile and profile.age:
        lines.append(f"Yosh: {profile.age}")
        lines.append(f"Maqsad: {profile.get_goal_display()}")
        if profile.bmi:
            lines.append(f"Tana massasi indeksi: {profile.bmi}")
    await message.answer("\n".join(lines), reply_markup=main_keyboard())


@router.message()
async def fallback(message: Message):
    account = await get_account(message.from_user.id)
    if not account:
        await message.answer("Boshlash uchun /start buyrug‘ini yuboring.")
        return
    await message.answer(
        "Tushunmadim 🤔\n\nQuyidagi menyudan foydalaning yoki /yordam buyrug‘ini yuboring.",
        reply_markup=main_keyboard(),
    )


# ---------------------------------------------------------------------------
# Ishga tushirish
# ---------------------------------------------------------------------------
async def main():
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN sozlanmagan. backend/.env faylini to‘ldiring.")

    bot = Bot(token=token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dispatcher = Dispatcher(storage=MemoryStorage())
    dispatcher.include_router(router)

    try:
        await bot.set_my_commands(
            [
                BotCommand(command="start", description="Bosh menyu"),
                BotCommand(command="holat", description="Bugungi ko‘rsatkichlar"),
                BotCommand(command="eslatmalar", description="Eslatmalarni sozlash"),
                BotCommand(command="suv", description="Suv qayd etish"),
                BotCommand(command="vazn", description="Vaznni saqlash"),
                BotCommand(command="ilova", description="Mini App'ni ochish"),
                BotCommand(command="profil", description="Profil ma’lumotlari"),
                BotCommand(command="yordam", description="Yordam"),
            ]
        )
    except TelegramAPIError as exc:
        logger.warning("Buyruqlar menyusini o‘rnatishda xatolik: %s", exc)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
    except TelegramAPIError as exc:
        logger.warning("Webhookni o‘chirishda xatolik: %s", exc)

    logger.info("Kun AI boti polling rejimida ishga tushdi")
    await dispatcher.start_polling(bot)
