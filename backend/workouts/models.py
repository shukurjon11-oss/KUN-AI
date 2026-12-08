from django.conf import settings
from django.db import models
from django.utils import timezone

CATEGORY_CHOICES = [
    ("chest", "Ko‘krak mushaklari"),
    ("abs", "Qorin mushaklari"),
    ("legs", "Oyoq mashqlari"),
    ("arms", "Qo‘l mashqlari"),
    ("shoulders", "Yelka mashqlari"),
    ("back", "Bel mashqlari"),
    ("cardio", "Kardio"),
    ("full_body", "Umumiy tana mashqlari"),
]

LEVEL_CHOICES = [
    ("beginner", "Boshlovchi"),
    ("intermediate", "O‘rta"),
    ("advanced", "Ilg‘or"),
]

AUDIENCE_CHOICES = [
    ("all", "Barchaga"),
    ("male", "Erkaklar uchun tavsiya"),
    ("female", "Ayollar uchun tavsiya"),
]


class Exercise(models.Model):
    name_uz = models.CharField("Nomi", max_length=120, unique=True)
    category = models.CharField("Toifa", max_length=20, choices=CATEGORY_CHOICES)
    level = models.CharField("Daraja", max_length=20, choices=LEVEL_CHOICES, default="beginner")
    sets = models.PositiveSmallIntegerField("To‘plam", default=3)
    reps = models.CharField("Takrorlash", max_length=40, default="10-12")
    rest_seconds = models.PositiveSmallIntegerField("Dam olish (sekund)", default=45)
    duration_min = models.PositiveSmallIntegerField("Davomiylik (daqiqa)", default=5)
    instructions = models.TextField("Bajarish ko‘rsatmasi")
    image = models.CharField("Rasm yo‘li", max_length=200, default="assets/images/workout.jpg")
    audience = models.CharField(
        "Tavsiya etilgan auditoriya", max_length=10, choices=AUDIENCE_CHOICES, default="all"
    )
    is_active = models.BooleanField("Faol", default=True)

    class Meta:
        verbose_name = "Mashq"
        verbose_name_plural = "Mashqlar"
        ordering = ["category", "level", "name_uz"]

    def __str__(self):
        return f"{self.name_uz} ({self.get_category_display()})"


class WorkoutSession(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workout_sessions"
    )
    name = models.CharField("Mashg‘ulot nomi", max_length=120, default="Mashg‘ulot")
    program_key = models.CharField("Dastur kaliti", max_length=40, blank=True)
    exercises = models.JSONField("Mashqlar", default=list, blank=True)
    started_at = models.DateTimeField("Boshlangan", default=timezone.now)
    finished_at = models.DateTimeField("Tugagan", null=True, blank=True)
    duration_minutes = models.PositiveSmallIntegerField("Davomiylik (daqiqa)", default=0)
    completed = models.BooleanField("Yakunlangan", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mashg‘ulot"
        verbose_name_plural = "Mashg‘ulotlar"
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.user} — {self.name} ({self.started_at:%d.%m.%Y})"


class ActivityLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activity_logs"
    )
    date = models.DateField("Sana", default=timezone.localdate, db_index=True)
    steps = models.PositiveIntegerField("Qadamlar", default=0)
    workout_minutes = models.PositiveSmallIntegerField("Mashq daqiqalari", default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Kunlik faollik"
        verbose_name_plural = "Kunlik faollik"
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(fields=["user", "date"], name="unique_activity_per_day")
        ]

    def __str__(self):
        return f"{self.user} — {self.date}: {self.steps} qadam"
