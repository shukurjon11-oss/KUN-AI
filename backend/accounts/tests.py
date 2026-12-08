import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

from django.test import TestCase, override_settings
from rest_framework.exceptions import PermissionDenied
from rest_framework.test import APIClient

from accounts.models import Profile, User, WeightEntry
from accounts.telegram_auth import InitDataError, validate_init_data
from nutrition.services import calculate_targets
from subscriptions.models import Plan
from subscriptions.services import ensure_plans, enforce_analysis_limit


def build_init_data(bot_token: str, user: dict, auth_date: int | None = None, tamper=False) -> str:
    pairs = {
        "auth_date": str(auth_date or int(time.time())),
        "query_id": "AAHdF6IQAAAAAN0Xoha",
        "user": json.dumps(user),
    }
    check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    digest = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    if tamper:
        digest = "0" * 64
    return urlencode({**pairs, "hash": digest})


@override_settings(TELEGRAM_BOT_TOKEN="123456:TEST-TOKEN")
class InitDataTests(TestCase):
    def test_valid_signature_is_accepted(self):
        telegram_user = {"id": 555001, "first_name": "Shukurjon", "last_name": "Abdulhakimov"}
        init_data = build_init_data("123456:TEST-TOKEN", telegram_user)
        result = validate_init_data(init_data, "123456:TEST-TOKEN", 86400)
        self.assertEqual(result["user"]["id"], 555001)

    def test_forged_signature_is_rejected(self):
        telegram_user = {"id": 555002, "first_name": "Test"}
        init_data = build_init_data("123456:TEST-TOKEN", telegram_user, tamper=True)
        with self.assertRaises(InitDataError):
            validate_init_data(init_data, "123456:TEST-TOKEN", 86400)

    def test_expired_session_is_rejected(self):
        telegram_user = {"id": 555003, "first_name": "Test"}
        old = int(time.time()) - 100000
        init_data = build_init_data("123456:TEST-TOKEN", telegram_user, auth_date=old)
        with self.assertRaises(InitDataError):
            validate_init_data(init_data, "123456:TEST-TOKEN", 86400)

    def test_telegram_login_creates_account_once(self):
        client = APIClient()
        telegram_user = {"id": 900001, "first_name": "Aziz", "last_name": "Karimov"}
        init_data = build_init_data("123456:TEST-TOKEN", telegram_user)

        first = client.post(
            "/api/accounts/auth/telegram/", {"init_data": init_data}, format="json"
        )
        self.assertEqual(first.status_code, 200, first.data)
        self.assertIn("access", first.data)
        second = client.post(
            "/api/accounts/auth/telegram/", {"init_data": init_data}, format="json"
        )
        self.assertEqual(second.status_code, 200)
        self.assertEqual(User.objects.filter(telegram_id=900001).count(), 1)
        self.assertTrue(Profile.objects.filter(user__telegram_id=900001).exists())


class TargetCalculationTests(TestCase):
    def test_weight_loss_targets_are_lower_than_tdee(self):
        user = User.objects.create_user(username="target-user")
        profile = user.profile
        profile.age = 25
        profile.gender = "male"
        profile.height_cm = 180
        profile.current_weight_kg = 80
        profile.target_weight_kg = 75
        profile.activity_level = "moderate"
        profile.goal = "lose"
        profile.save()

        targets = calculate_targets(profile)
        self.assertLess(targets["calories"], targets["tdee"])
        self.assertGreaterEqual(targets["calories"], 1500)
        self.assertGreater(targets["protein_g"], 0)
        self.assertTrue(1500 <= targets["water_ml"] <= 4500)
        self.assertEqual(targets["is_estimate"], True)

    def test_pregnancy_increases_water_target(self):
        user = User.objects.create_user(username="pregnant-user")
        profile = user.profile
        profile.gender = "female"
        profile.age = 28
        profile.height_cm = 165
        profile.current_weight_kg = 62
        profile.activity_level = "light"
        profile.is_pregnant = True
        profile.save()

        targets = calculate_targets(profile)
        profile.is_pregnant = False
        profile.save()
        without = calculate_targets(profile)
        self.assertGreaterEqual(targets["water_ml"], without["water_ml"])


class OnboardingTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="onboard", first_name="Shukurjon")
        self.client.force_authenticate(self.user)

    def payload(self, **overrides):
        data = {
            "first_name": "Shukurjon",
            "last_name": "Abdulhakimov",
            "age": 25,
            "gender": "male",
            "height_cm": "180.0",
            "current_weight_kg": "82.5",
            "target_weight_kg": "75.0",
            "activity_level": "moderate",
            "goal": "lose",
            "health_notes": "",
            "has_medical_condition": False,
            "is_pregnant": False,
            "has_injury": False,
        }
        data.update(overrides)
        return data

    def test_onboarding_saves_profile_and_weight(self):
        response = self.client.post("/api/accounts/onboarding/", self.payload(), format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.user.refresh_from_db()
        self.assertEqual(self.user.last_name, "Abdulhakimov")
        self.assertTrue(self.user.profile.onboarding_completed)
        self.assertTrue(WeightEntry.objects.filter(user=self.user).exists())
        self.assertIn("targets", response.data)

    def test_goal_target_mismatch_is_rejected(self):
        response = self.client.post(
            "/api/accounts/onboarding/",
            self.payload(target_weight_kg="90.0"),
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("target_weight_kg", str(response.data))

    def test_profile_update_changes_name(self):
        self.client.post("/api/accounts/onboarding/", self.payload(), format="json")
        response = self.client.patch(
            "/api/accounts/profile/", {"first_name": "Bekzod", "age": 26}, format="json"
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Bekzod")
        self.assertEqual(self.user.profile.age, 26)


class PlanLimitTests(TestCase):
    def setUp(self):
        ensure_plans()
        self.user = User.objects.create_user(username="limit-user")

    def test_free_plan_blocks_second_analysis(self):
        from meals.models import MealAnalysisLog

        MealAnalysisLog.objects.create(
            user=self.user, image="analyses/test.jpg", success=True
        )
        with self.assertRaises(PermissionDenied):
            enforce_analysis_limit(self.user)

    def test_pro_plan_allows_three(self):
        from datetime import timedelta

        from django.utils import timezone

        from subscriptions.models import Subscription

        plan = Plan.objects.get(code="pro")
        Subscription.objects.create(
            user=self.user,
            plan=plan,
            expires_at=timezone.now() + timedelta(days=30),
        )
        from meals.models import MealAnalysisLog

        MealAnalysisLog.objects.create(user=self.user, image="analyses/a.jpg", success=True)
        usage = enforce_analysis_limit(self.user)
        self.assertEqual(usage["limit"], 3)
        self.assertEqual(usage["remaining"], 2)
