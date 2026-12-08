from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import User
from meals.models import FoodItem, MealEntry
from subscriptions.models import Plan, Subscription
from subscriptions.services import ensure_plans


class MealFlowTests(TestCase):
    def setUp(self):
        ensure_plans()
        self.user = User.objects.create_user(username="meal-user")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_manual_meal_creation_uses_food_catalog(self):
        food = FoodItem.objects.create(
            name_uz="Test guruch",
            category="grain",
            calories_per_100g=130,
            protein_per_100g=2.7,
            fat_per_100g=0.3,
            carbs_per_100g=28,
        )
        response = self.client.post(
            "/api/meals/entries/",
            {"food_id": food.id, "portion_grams": 200, "meal_type": "lunch"},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        entry = MealEntry.objects.get(user=self.user)
        self.assertEqual(entry.calories, 260)
        self.assertEqual(entry.name, "Test guruch")

    def test_meal_requires_calories_or_food(self):
        response = self.client.post(
            "/api/meals/entries/",
            {"name": "Noma’lum taom", "meal_type": "lunch"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_dashboard_aggregates_real_entries(self):
        MealEntry.objects.create(
            user=self.user, name="Nonushta", calories=400, protein_g=20, date=timezone.localdate()
        )
        MealEntry.objects.create(
            user=self.user, name="Tushlik", calories=600, protein_g=30, date=timezone.localdate()
        )
        response = self.client.get("/api/reports/dashboard/")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["totals"]["calories"], 1000)
        self.assertEqual(response.data["totals"]["protein_g"], 50.0)

    def test_free_plan_cannot_open_weekly_report(self):
        response = self.client.get("/api/reports/weekly/")
        self.assertEqual(response.status_code, 403)

    def test_pro_plan_opens_weekly_report(self):
        plan = Plan.objects.get(code="pro")
        Subscription.objects.create(
            user=self.user, plan=plan, expires_at=timezone.now() + timedelta(days=30)
        )
        response = self.client.get("/api/reports/weekly/")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(len(response.data["series"]), 7)

    def test_ai_chat_requires_pro_plan(self):
        response = self.client.post("/api/ai/chat/", {"message": "Nima yesam bo‘ladi?"}, format="json")
        self.assertEqual(response.status_code, 403)


class HydrationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="water-user")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_add_water_updates_today_total(self):
        response = self.client.post("/api/hydration/logs/", {"amount_ml": 250}, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["total_ml"], 250)
        response = self.client.post("/api/hydration/logs/", {"amount_ml": 500}, format="json")
        self.assertEqual(response.data["total_ml"], 750)
        self.assertGreater(response.data["goal_ml"], 0)

    def test_invalid_amount_is_rejected(self):
        response = self.client.post("/api/hydration/logs/", {"amount_ml": 9000}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_user_cannot_delete_foreign_log(self):
        from hydration.models import WaterLog

        other = User.objects.create_user(username="other-water")
        log = WaterLog.objects.create(user=other, amount_ml=250)
        response = self.client.delete(f"/api/hydration/logs/{log.id}/")
        self.assertEqual(response.status_code, 404)


class SleepTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="sleep-user")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_sleep_duration_is_computed(self):
        wake = timezone.now() - timedelta(hours=1)
        bed = wake - timedelta(hours=7, minutes=30)
        response = self.client.post(
            "/api/sleep/logs/",
            {
                "bedtime": bed.isoformat(),
                "wake_time": wake.isoformat(),
                "quality": 4,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(float(response.data["sleep"]["duration_hours"]), 7.5)

    def test_wake_before_bedtime_is_rejected(self):
        now = timezone.now()
        response = self.client.post(
            "/api/sleep/logs/",
            {
                "bedtime": now.isoformat(),
                "wake_time": (now - timedelta(hours=2)).isoformat(),
                "quality": 3,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
