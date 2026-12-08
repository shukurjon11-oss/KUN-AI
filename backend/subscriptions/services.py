"""Single source of truth for plan limits.

Limits live in the database and are enforced on the server for every request.
"""
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied

from .models import Plan, Subscription

PLAN_DEFAULTS = {
    "free": {
        "name": "Free",
        "tagline": "Bepul — asosiy imkoniyatlar",
        "price_uzs": 0,
        "daily_analysis_limit": 1,
        "has_ai_chat": False,
        "chat_daily_limit": 0,
        "has_detailed_reports": False,
        "has_advanced_stats": False,
        "sort_order": 1,
        "features": [
            "Kuniga 1 ta ovqat rasmini tahlil qilish",
            "Kaloriya hisoblash",
            "Suv va uyqu nazorati",
            "Sport tavsiyalari",
            "Oddiy ovqatlanish tavsiyalari",
            "Kunlik hisobot",
            "Avtomatik sog‘lom turmush rejasi",
        ],
    },
    "pro": {
        "name": "Pro",
        "tagline": "3 ta tahlil/kun va AI yordamchi",
        "price_uzs": 29900,
        "daily_analysis_limit": 3,
        "has_ai_chat": True,
        "chat_daily_limit": 50,
        "has_detailed_reports": True,
        "has_advanced_stats": False,
        "sort_order": 2,
        "features": [
            "Kuniga 3 ta ovqat rasmini tahlil qilish",
            "Batafsil kaloriya va makroelementlar",
            "Haftalik va oylik hisobot",
            "Shaxsiy ovqatlanish rejasi",
            "AI suhbat yordamchisi",
            "Batafsil statistika",
        ],
    },
    "pro_plus": {
        "name": "Pro+",
        "tagline": "7 ta tahlil/kun va kengaytirilgan AI",
        "price_uzs": 49900,
        "daily_analysis_limit": 7,
        "has_ai_chat": True,
        "chat_daily_limit": 200,
        "has_detailed_reports": True,
        "has_advanced_stats": True,
        "sort_order": 3,
        "features": [
            "Kuniga 7 ta ovqat rasmini tahlil qilish",
            "PRO tarifidagi barcha funksiyalar",
            "Kengaytirilgan AI yordamchi",
            "Batafsil shaxsiy tavsiyalar",
            "Kengaytirilgan statistika",
            "Qo‘shimcha shaxsiy rejalashtirish",
        ],
    },
}


def get_plan_by_code(code: str) -> Plan:
    defaults = PLAN_DEFAULTS.get(code, PLAN_DEFAULTS["free"]).copy()
    defaults.pop("sort_order", None)
    sort_order = PLAN_DEFAULTS.get(code, PLAN_DEFAULTS["free"]).get("sort_order", 99)
    plan, _ = Plan.objects.get_or_create(
        code=code, defaults={**defaults, "sort_order": sort_order}
    )
    return plan


def ensure_plans() -> dict:
    return {code: get_plan_by_code(code) for code in PLAN_DEFAULTS}


def get_free_plan() -> Plan:
    return get_plan_by_code(Plan.CODE_FREE)


def get_active_subscription(user):
    if not user or not user.is_authenticated:
        return None
    now = timezone.now()
    return (
        Subscription.objects.filter(user=user, is_active=True, expires_at__gt=now)
        .select_related("plan")
        .order_by("-expires_at")
        .first()
    )


def get_plan_for_user(user) -> Plan:
    subscription = get_active_subscription(user)
    return subscription.plan if subscription else get_free_plan()


def daily_analysis_usage(user) -> dict:
    from meals.models import MealAnalysisLog

    plan = get_plan_for_user(user)
    used = MealAnalysisLog.objects.filter(
        user=user,
        success=True,
        created_at__date=timezone.localdate(),
    ).count()
    limit = plan.daily_analysis_limit
    return {
        "used": used,
        "limit": limit,
        "remaining": max(0, limit - used),
        "plan_code": plan.code,
        "plan_name": plan.name,
    }


def enforce_analysis_limit(user) -> dict:
    usage = daily_analysis_usage(user)
    if usage["remaining"] <= 0:
        raise PermissionDenied(
            detail=(
                f"Bugungi rasm tahlili limiti tugadi ({usage['limit']} ta). "
                "Ertaga yangilanadi yoki kattaroq tarifga o‘ting."
            )
        )
    return usage


def chat_usage(user) -> dict:
    from ai_assistant.models import ChatMessage

    plan = get_plan_for_user(user)
    used = ChatMessage.objects.filter(
        user=user,
        role=ChatMessage.ROLE_USER,
        created_at__date=timezone.localdate(),
    ).count()
    limit = plan.chat_daily_limit
    return {
        "used": used,
        "limit": limit,
        "remaining": max(0, limit - used),
        "plan_code": plan.code,
    }


def enforce_chat_access(user) -> dict:
    plan = get_plan_for_user(user)
    if not plan.has_ai_chat or plan.chat_daily_limit <= 0:
        raise PermissionDenied(
            detail="AI suhbat yordamchisi faqat PRO va PRO+ tariflarida mavjud."
        )
    usage = chat_usage(user)
    if usage["remaining"] <= 0:
        raise PermissionDenied(
            detail=(
                f"Bugungi AI suhbat limiti tugadi ({usage['limit']} xabar). "
                "Ertaga yangilanadi."
            )
        )
    return usage


@transaction.atomic
def activate_subscription(user, plan: Plan, period: str = "month", payment=None) -> Subscription:
    now = timezone.now()
    if plan.code == Plan.CODE_FREE:
        Subscription.objects.filter(user=user, is_active=True).update(is_active=False)
        return None  # free plan needs no row

    current = get_active_subscription(user)
    start = now
    if current and current.plan_id == plan.id:
        start = current.expires_at
    Subscription.objects.filter(user=user, is_active=True).update(is_active=False)

    days = 365 if period == Subscription.PERIOD_YEAR else 30
    subscription = Subscription.objects.create(
        user=user,
        plan=plan,
        period=period,
        started_at=now,
        expires_at=start + timedelta(days=days),
        is_active=True,
    )
    if payment is not None:
        payment.subscription = subscription
        payment.save(update_fields=["subscription"])
    return subscription


def plan_snapshot(user) -> dict:
    plan = get_plan_for_user(user)
    subscription = get_active_subscription(user)
    usage = daily_analysis_usage(user)
    return {
        "plan": {
            "code": plan.code,
            "name": plan.name,
            "price_uzs": plan.price_uzs,
            "daily_analysis_limit": plan.daily_analysis_limit,
            "has_ai_chat": plan.has_ai_chat,
            "has_detailed_reports": plan.has_detailed_reports,
            "has_advanced_stats": plan.has_advanced_stats,
        },
        "expires_at": subscription.expires_at if subscription else None,
        "usage": usage,
    }
