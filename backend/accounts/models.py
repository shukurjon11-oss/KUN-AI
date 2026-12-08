from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Account identified by Telegram ID (Mini App) or by Django login."""

    telegram_id = models.BigIntegerField("Telegram ID", unique=True, null=True, blank=True)
    phone = models.CharField("Telefon raqami", max_length=24, blank=True)
    is_blocked = models.BooleanField("Bloklangan", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ["-date_joined"]

    @property
    def display_name(self):
        name = (self.first_name or "").strip()
        return name or self.username

    def __str__(self):
        return f"{self.display_name} ({self.telegram_id or self.username})"


class Profile(models.Model):
    GENDER_MALE = "male"
    GENDER_FEMALE = "female"
    GENDER_CHOICES = [
        (GENDER_MALE, "Erkak"),
        (GENDER_FEMALE, "Ayol"),
    ]

    ACTIVITY_CHOICES = [
        ("sedentary", "Kam harakat"),
        ("light", "Yengil faollik"),
        ("moderate", "O‘rtacha faollik"),
        ("active", "Faol"),
        ("very_active", "Juda faol"),
    ]

    GOAL_CHOICES = [
        ("lose", "Ozish"),
        ("maintain", "Vaznni saqlash"),
        ("gain", "Vazn olish"),
        ("healthy", "Umumiy sog‘lom turmush tarzi"),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile", verbose_name="Foydalanuvchi"
    )
    age = models.PositiveSmallIntegerField("Yosh", null=True, blank=True)
    gender = models.CharField("Jins", max_length=10, choices=GENDER_CHOICES, blank=True)
    height_cm = models.DecimalField("Bo‘y (sm)", max_digits=5, decimal_places=1, null=True, blank=True)
    current_weight_kg = models.DecimalField(
        "Hozirgi vazn (kg)", max_digits=5, decimal_places=1, null=True, blank=True
    )
    target_weight_kg = models.DecimalField(
        "Maqsad vazn (kg)", max_digits=5, decimal_places=1, null=True, blank=True
    )
    activity_level = models.CharField(
        "Faollik darajasi", max_length=20, choices=ACTIVITY_CHOICES, default="light"
    )
    goal = models.CharField("Maqsad", max_length=20, choices=GOAL_CHOICES, default="healthy")

    health_notes = models.TextField("Tibbiy holat / eslatmalar", blank=True)
    has_medical_condition = models.BooleanField("Tibbiy holati bor", default=False)
    is_pregnant = models.BooleanField("Homiladorlik", default=False)
    has_injury = models.BooleanField("Jarohati bor", default=False)

    onboarding_completed = models.BooleanField("Ro‘yxatdan o‘tish yakunlangan", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profillar"

    @property
    def display_name(self):
        full = f"{self.user.first_name} {self.user.last_name}".strip()
        return full or self.user.username

    @property
    def bmi(self):
        if not self.height_cm or not self.current_weight_kg:
            return None
        height_m = float(self.height_cm) / 100
        if height_m <= 0:
            return None
        return round(float(self.current_weight_kg) / (height_m**2), 1)

    def __str__(self):
        return f"Profil: {self.display_name}"


class WeightEntry(models.Model):
    """Real weight measurements — never predicted from food photos."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="weight_entries")
    weight_kg = models.DecimalField("Vazn (kg)", max_digits=5, decimal_places=1)
    measured_at = models.DateField("O‘lchov sanasi", default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Vazn o‘lchovi"
        verbose_name_plural = "Vazn o‘lchovlari"
        ordering = ["-measured_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "measured_at"], name="unique_weight_per_day")
        ]

    def __str__(self):
        return f"{self.user.display_name}: {self.weight_kg} kg ({self.measured_at})"
