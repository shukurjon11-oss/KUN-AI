from datetime import timedelta

from django.db.models import Count, Sum
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Profile, WeightEntry
from common.permissions import IsNotBlocked
from common.progress import day_metrics, insight, streak, week_overview
from hydration.models import WaterLog
from meals.models import MealEntry
from meals.serializers import MealEntrySerializer
from meals.services import day_summary
from nutrition.services import calculate_targets, daily_plan
from sleep.models import SleepLog
from subscriptions.services import get_plan_for_user, plan_snapshot
from workouts.models import ActivityLog, WorkoutSession

WEEKDAY_LABELS = ["Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"]


def _day_or_param(request):
    raw = request.query_params.get("date")
    if raw:
        parsed = parse_date(raw)
        if not parsed:
            return None
        return parsed
    return timezone.localdate()


def _water_total(user, day):
    return (
        WaterLog.objects.filter(user=user, date=day).aggregate(total=Sum("amount_ml"))["total"] or 0
    )


def _sleep_hours(user, day):
    log = SleepLog.objects.filter(user=user, date=day).first()
    return float(log.duration_hours) if log else 0


def _activity(user, day):
    log = ActivityLog.objects.filter(user=user, date=day).first()
    return {"steps": log.steps if log else 0, "workout_minutes": log.workout_minutes if log else 0}


def _latest_weight(user):
    entry = WeightEntry.objects.filter(user=user).order_by("-measured_at").first()
    return float(entry.weight_kg) if entry else None


def _score(user, day, targets):
    totals = day_summary(user, day)["totals"]
    water = _water_total(user, day)
    activity = _activity(user, day)
    sleep = _sleep_hours(user, day)
    checks = 0
    if totals["calories"] > 0 and 0.8 * targets["calories"] <= totals["calories"] <= 1.1 * targets["calories"]:
        checks += 1
    if targets["water_ml"] and water >= 0.9 * targets["water_ml"]:
        checks += 1
    if activity["steps"] >= 5000:
        checks += 1
    if sleep >= targets["sleep_hours_min"]:
        checks += 1
    return round(checks / 4 * 100)


def _series(user, start, days):
    end = start + timedelta(days=days - 1)
    meals = {
        row["date"]: row
        for row in MealEntry.objects.filter(user=user, date__range=(start, end))
        .values("date")
        .annotate(
            calories=Sum("calories"),
            protein=Sum("protein_g"),
            fat=Sum("fat_g"),
            carbs=Sum("carbs_g"),
        )
    }
    water = {
        row["date"]: row["total"] or 0
        for row in WaterLog.objects.filter(user=user, date__range=(start, end))
        .values("date")
        .annotate(total=Sum("amount_ml"))
    }
    activity = {row["date"]: row for row in ActivityLog.objects.filter(user=user, date__range=(start, end)).values("date", "steps", "workout_minutes")}
    sleep = {
        row["date"]: row
        for row in SleepLog.objects.filter(user=user, date__range=(start, end)).values(
            "date", "duration_hours"
        )
    }
    sessions = {
        row["started_at__date"]: row["count"]
        for row in WorkoutSession.objects.filter(
            user=user, completed=True, started_at__date__range=(start, end)
        )
        .values("started_at__date")
        .annotate(count=Count("id"))
    }

    result = []
    for offset in range(days):
        day = start + timedelta(days=offset)
        meal_row = meals.get(day, {})
        act = activity.get(day, {})
        result.append(
            {
                "date": day.isoformat(),
                "label": WEEKDAY_LABELS[day.weekday()],
                "day_number": day.day,
                "calories": meal_row.get("calories") or 0,
                "protein_g": float(meal_row.get("protein") or 0),
                "fat_g": float(meal_row.get("fat") or 0),
                "carbs_g": float(meal_row.get("carbs") or 0),
                "water_ml": water.get(day, 0),
                "steps": act.get("steps", 0),
                "workout_minutes": act.get("workout_minutes", 0),
                "workouts": sessions.get(day, 0),
                "sleep_hours": float(sleep.get(day, {}).get("duration_hours") or 0),
            }
        )
    return result


def _weight_change(user, start, end):
    entries = list(
        WeightEntry.objects.filter(user=user, measured_at__range=(start, end)).order_by("measured_at")
    )
    if len(entries) < 2:
        return {"start": None, "end": None, "change": None, "entries": len(entries)}
    return {
        "start": float(entries[0].weight_kg),
        "end": float(entries[-1].weight_kg),
        "change": round(float(entries[-1].weight_kg) - float(entries[0].weight_kg), 1),
        "entries": len(entries),
    }


class DashboardView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        day = _day_or_param(request)
        if not day:
            return Response({"detail": "Sana formati noto‘g‘ri."}, status=400)

        profile, _ = Profile.objects.get_or_create(user=request.user)
        summary = day_summary(request.user, day)
        targets = summary["targets"]
        water = _water_total(request.user, day)
        activity = _activity(request.user, day)
        sleep = _sleep_hours(request.user, day)
        plan = daily_plan(profile, targets)
        meals = MealEntry.objects.filter(user=request.user, date=day).order_by("-consumed_at")[:8]
        streak_info = streak(request.user, day)
        metrics = day_metrics(request.user, day)

        return Response(
            {
                "date": day,
                "user": {
                    "first_name": request.user.first_name,
                    "last_name": request.user.last_name,
                    "full_name": f"{request.user.first_name} {request.user.last_name}".strip(),
                },
                "targets": targets,
                "totals": summary["totals"],
                "remaining_calories": summary["remaining_calories"],
                "calorie_percent": summary["calorie_percent"],
                "water": {
                    "total_ml": water,
                    "goal_ml": targets["water_ml"],
                    "percent": min(100, round(water / targets["water_ml"] * 100))
                    if targets["water_ml"]
                    else 0,
                },
                "activity": activity,
                "sleep": {
                    "hours": sleep,
                    "recommended_min": targets["sleep_hours_min"],
                    "recommended_max": targets["sleep_hours_max"],
                },
                "meals": MealEntrySerializer(meals, many=True, context={"request": request}).data,
                "plan": plan,
                "score": _score(request.user, day, targets),
                "weight_kg": _latest_weight(request.user),
                "subscription": plan_snapshot(request.user),
                "meal_plan": summary,
                "streak": streak_info,
                "week": week_overview(request.user, targets, day, 7),
                "insight": insight(
                    metrics,
                    targets,
                    streak_info["current"],
                    hour=timezone.localtime().hour,
                ),
                "notifications": {
                    "unread": request.user.notification_logs.filter(
                        status="sent", is_read=False
                    ).count()
                },
            }
        )


class DailyReportView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        day = _day_or_param(request)
        if not day:
            return Response({"detail": "Sana formati noto‘g‘ri."}, status=400)

        profile, _ = Profile.objects.get_or_create(user=request.user)
        targets = calculate_targets(profile)
        summary = day_summary(request.user, day)
        water = _water_total(request.user, day)
        activity = _activity(request.user, day)
        sleep_log = SleepLog.objects.filter(user=request.user, date=day).first()
        workouts = WorkoutSession.objects.filter(
            user=request.user, completed=True, started_at__date=day
        )
        weight = WeightEntry.objects.filter(user=request.user, measured_at=day).first()
        week_start = day - timedelta(days=6)
        weight_history = _weight_change(request.user, week_start, day)

        return Response(
            {
                "date": day,
                "targets": targets,
                "totals": summary["totals"],
                "remaining_calories": summary["remaining_calories"],
                "calorie_percent": summary["calorie_percent"],
                "water": {"total_ml": water, "goal_ml": targets["water_ml"]},
                "activity": activity,
                "sleep": {
                    "hours": float(sleep_log.duration_hours) if sleep_log else 0,
                    "quality": sleep_log.quality if sleep_log else None,
                    "recommended_min": targets["sleep_hours_min"],
                    "recommended_max": targets["sleep_hours_max"],
                },
                "workouts": [
                    {"name": item.name, "duration_minutes": item.duration_minutes} for item in workouts
                ],
                "weight": {
                    "today": float(weight.weight_kg) if weight else None,
                    "change_7d": weight_history["change"],
                },
                "score": _score(request.user, day, targets),
                "meals": MealEntrySerializer(
                    MealEntry.objects.filter(user=request.user, date=day).order_by("consumed_at"),
                    many=True,
                    context={"request": request},
                ).data,
            }
        )


class WeeklyReportView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        plan = get_plan_for_user(request.user)
        if not plan.has_detailed_reports:
            raise PermissionDenied(
                detail="Haftalik hisobot PRO va PRO+ tariflarida mavjud. Tarifni yangilang."
            )
        end = _day_or_param(request) or timezone.localdate()
        start = end - timedelta(days=6)
        profile, _ = Profile.objects.get_or_create(user=request.user)
        targets = calculate_targets(profile)
        series = _series(request.user, start, 7)
        recorded = [item for item in series if item["calories"] > 0]
        total_calories = sum(item["calories"] for item in series)
        water_total = sum(item["water_ml"] for item in series)
        sleep_values = [item["sleep_hours"] for item in series if item["sleep_hours"] > 0]

        return Response(
            {
                "period": "week",
                "start": start,
                "end": end,
                "series": series,
                "targets": targets,
                "summary": {
                    "total_calories": total_calories,
                    "average_calories": round(total_calories / 7),
                    "days_recorded": len(recorded),
                    "protein_g": round(sum(item["protein_g"] for item in series)),
                    "fat_g": round(sum(item["fat_g"] for item in series)),
                    "carbs_g": round(sum(item["carbs_g"] for item in series)),
                    "water_ml": water_total,
                    "average_water_ml": round(water_total / 7),
                    "steps": sum(item["steps"] for item in series),
                    "average_steps": round(sum(item["steps"] for item in series) / 7),
                    "workouts": sum(item["workouts"] for item in series),
                    "average_sleep_hours": round(sum(sleep_values) / len(sleep_values), 1)
                    if sleep_values
                    else 0,
                    "weight_change": _weight_change(request.user, start, end),
                },
                "score": _score(request.user, end, targets),
            }
        )


class MonthlyReportView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        plan = get_plan_for_user(request.user)
        if not plan.has_detailed_reports:
            raise PermissionDenied(
                detail="Oylik hisobot PRO va PRO+ tariflarida mavjud. Tarifni yangilang."
            )
        end = _day_or_param(request) or timezone.localdate()
        start = end - timedelta(days=29)
        profile, _ = Profile.objects.get_or_create(user=request.user)
        targets = calculate_targets(profile)
        series = _series(request.user, start, 30)
        recorded = [item for item in series if item["calories"] > 0]

        return Response(
            {
                "period": "month",
                "start": start,
                "end": end,
                "series": series,
                "targets": targets,
                "summary": {
                    "total_calories": sum(item["calories"] for item in series),
                    "average_calories": round(
                        sum(item["calories"] for item in series) / 30
                    ),
                    "days_recorded": len(recorded),
                    "protein_g": round(sum(item["protein_g"] for item in series)),
                    "fat_g": round(sum(item["fat_g"] for item in series)),
                    "carbs_g": round(sum(item["carbs_g"] for item in series)),
                    "water_ml": sum(item["water_ml"] for item in series),
                    "steps": sum(item["steps"] for item in series),
                    "average_steps": round(sum(item["steps"] for item in series) / 30),
                    "workouts": sum(item["workouts"] for item in series),
                    "weight_change": _weight_change(request.user, start, end),
                    "advanced": plan.has_advanced_stats,
                },
                "score": _score(request.user, end, targets),
            }
        )


class WeightHistoryView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        entries = WeightEntry.objects.filter(user=request.user).order_by("measured_at")[:120]
        return Response(
            {
                "entries": [
                    {
                        "date": entry.measured_at.isoformat(),
                        "weight_kg": float(entry.weight_kg),
                    }
                    for entry in entries
                ]
            }
        )
