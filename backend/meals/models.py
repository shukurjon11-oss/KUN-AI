from django.conf import settings
from django.db import models
from django.utils import timezone

MEAL_TYPES = [
    ("breakfast", "Nonushta"),
    ("lunch", "Tushlik"),
    ("dinner", "Kechki ovqat"),
    ("snack", "Gazak"),
]


class FoodItem(models.Model):
    """Reference nutrition values per 100 g, used for manual entry."""

    CATEGORY_CHOICES = [
        ("national", "Milliy taomlar"),
        ("protein", "Oqsil manbalari"),
        ("grain", "Don va yorma"),
        ("vegetable", "Sabzavotlar"),
        ("fruit", "Mevalar"),
        ("dairy", "Sut mahsulotlari"),
        ("drink", "Ichimliklar"),
        ("other", "Boshqa"),
    ]

    name_uz = models.CharField("Nomi", max_length=120, unique=True)
    category = models.CharField("Toifa", max_length=20, choices=CATEGORY_CHOICES, default="other")
    calories_per_100g = models.PositiveIntegerField("Kaloriya / 100 g")
    protein_per_100g = models.DecimalField("Oqsil / 100 g", max_digits=5, decimal_places=1, default=0)
    fat_per_100g = models.DecimalField("Yog‘ / 100 g", max_digits=5, decimal_places=1, default=0)
    carbs_per_100g = models.DecimalField("Uglevod / 100 g", max_digits=5, decimal_places=1, default=0)
    default_serving_g = models.PositiveIntegerField("Odatiy porsiya (g)", default=100)
    aliases = models.CharField("Boshqa nomlari", max_length=200, blank=True)

    class Meta:
        verbose_name = "Oziq-ovqat"
        verbose_name_plural = "Oziq-ovqat bazasi"
        ordering = ["name_uz"]

    def nutrition_for(self, grams: float) -> dict:
        ratio = float(grams) / 100
        return {
            "calories": round(self.calories_per_100g * ratio),
            "protein_g": round(float(self.protein_per_100g) * ratio, 1),
            "fat_g": round(float(self.fat_per_100g) * ratio, 1),
            "carbs_g": round(float(self.carbs_per_100g) * ratio, 1),
        }

    def __str__(self):
        return f"{self.name_uz} — {self.calories_per_100g} kcal/100g"


class MealEntry(models.Model):
    SOURCE_MANUAL = "manual"
    SOURCE_AI = "ai"
    SOURCE_CHOICES = [
        (SOURCE_MANUAL, "Qo‘lda kiritilgan"),
        (SOURCE_AI, "AI tahlili"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="meals"
    )
    name = models.CharField("Taom nomi", max_length=200)
    meal_type = models.CharField("Ovqat turi", max_length=20, choices=MEAL_TYPES, default="lunch")
    portion_grams = models.PositiveIntegerField("Porsiya (g)", default=0)
    calories = models.PositiveIntegerField("Kaloriya", default=0)
    protein_g = models.DecimalField("Oqsil (g)", max_digits=6, decimal_places=1, default=0)
    fat_g = models.DecimalField("Yog‘ (g)", max_digits=6, decimal_places=1, default=0)
    carbs_g = models.DecimalField("Uglevod (g)", max_digits=6, decimal_places=1, default=0)
    image = models.ImageField("Rasm", upload_to="meals/%Y/%m/", blank=True, null=True)
    source = models.CharField("Manba", max_length=10, choices=SOURCE_CHOICES, default=SOURCE_MANUAL)
    ai_confidence = models.FloatField("AI ishonch darajasi", null=True, blank=True)
    ai_advice = models.TextField("AI tavsiyasi", blank=True)
    consumed_at = models.DateTimeField("Iste’mol vaqti", default=timezone.now)
    date = models.DateField("Sana", default=timezone.localdate, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ovqat yozuvi"
        verbose_name_plural = "Ovqat yozuvlari"
        ordering = ["-consumed_at"]

    def save(self, *args, **kwargs):
        if self.consumed_at:
            self.date = timezone.localtime(self.consumed_at).date()
        super().save(*args, **kwargs)

    @property
    def meal_type_label(self):
        return dict(MEAL_TYPES).get(self.meal_type, self.meal_type)

    def __str__(self):
        return f"{self.name} — {self.calories} kcal"


class MealAnalysisLog(models.Model):
    STATUS_PREVIEW = "preview"
    STATUS_SAVED = "saved"
    STATUS_CHOICES = [
        (STATUS_PREVIEW, "Ko‘rib chiqilmoqda"),
        (STATUS_SAVED, "Saqlangan"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="meal_analyses"
    )
    image = models.ImageField("Rasm", upload_to="analyses/%Y/%m/")
    meal_type = models.CharField("Ovqat turi", max_length=20, choices=MEAL_TYPES, default="lunch")
    status = models.CharField("Holat", max_length=10, choices=STATUS_CHOICES, default=STATUS_PREVIEW)
    result = models.JSONField("AI natijasi", default=dict, blank=True)
    provider = models.CharField("Provayder", max_length=120, blank=True)
    confidence = models.FloatField("Ishonch darajasi", null=True, blank=True)
    tokens_used = models.PositiveIntegerField("Sarflangan token", default=0)
    success = models.BooleanField("Muvaffaqiyatli", default=False)
    error = models.TextField("Xatolik", blank=True)
    saved_meal = models.ForeignKey(
        MealEntry, on_delete=models.SET_NULL, null=True, blank=True, related_name="analysis"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "AI tahlil jurnali"
        verbose_name_plural = "AI tahlil jurnali"
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.user} — {self.status}"
