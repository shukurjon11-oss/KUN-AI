from django.core.management.base import BaseCommand
from django.db import transaction

from meals.models import FoodItem
from meals.seed_data import FOODS
from subscriptions.services import ensure_plans
from workouts.models import Exercise
from workouts.seed_data import EXERCISES


class Command(BaseCommand):
    help = "Tariflar, oziq-ovqat bazasi va mashqlar katalogini yaratadi (takroriy ishlatsa bo‘ladi)."

    @transaction.atomic
    def handle(self, *args, **options):
        plans = ensure_plans()
        self.stdout.write(f"Tariflar tayyor: {', '.join(plans)}")

        foods_created = 0
        for row in FOODS:
            _, created = FoodItem.objects.update_or_create(
                name_uz=row["name_uz"], defaults=row
            )
            foods_created += int(created)
        self.stdout.write(f"Oziq-ovqat bazasi: {FoodItem.objects.count()} ta ({foods_created} yangi)")

        exercises_created = 0
        for row in EXERCISES:
            _, created = Exercise.objects.update_or_create(
                name_uz=row["name_uz"], defaults=row
            )
            exercises_created += int(created)
        self.stdout.write(
            f"Mashqlar: {Exercise.objects.count()} ta ({exercises_created} yangi)"
        )
        self.stdout.write(self.style.SUCCESS("Katalog muvaffaqiyatli tayyorlandi."))
