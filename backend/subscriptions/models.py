from django.conf import settings
from django.db import models
from django.utils import timezone


class Plan(models.Model):
    CODE_FREE = "free"
    CODE_PRO = "pro"
    CODE_PRO_PLUS = "pro_plus"
    CODE_CHOICES = [
        (CODE_FREE, "Free"),
        (CODE_PRO, "Pro"),
        (CODE_PRO_PLUS, "Pro+"),
    ]

    code = models.CharField("Kod", max_length=20, choices=CODE_CHOICES, unique=True)
    name = models.CharField("Nomi", max_length=50)
    tagline = models.CharField("Qisqa izoh", max_length=160, blank=True)
    price_uzs = models.PositiveIntegerField("Narx (so‘m/oy)", default=0)
    daily_analysis_limit = models.PositiveSmallIntegerField("Kunlik rasm tahlili", default=1)
    has_ai_chat = models.BooleanField("AI suhbat", default=False)
    chat_daily_limit = models.PositiveSmallIntegerField("Kunlik AI xabari", default=0)
    has_detailed_reports = models.BooleanField("Batafsil hisobotlar", default=False)
    has_advanced_stats = models.BooleanField("Kengaytirilgan statistika", default=False)
    features = models.JSONField("Imkoniyatlar", default=list, blank=True)
    sort_order = models.PositiveSmallIntegerField("Tartib", default=0)
    is_active = models.BooleanField("Faol", default=True)

    class Meta:
        verbose_name = "Tarif"
        verbose_name_plural = "Tariflar"
        ordering = ["sort_order", "price_uzs"]

    def __str__(self):
        return f"{self.name} ({self.price_uzs} so‘m)"


class Subscription(models.Model):
    PERIOD_MONTH = "month"
    PERIOD_YEAR = "year"
    PERIOD_CHOICES = [(PERIOD_MONTH, "Oylik"), (PERIOD_YEAR, "Yillik")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscriptions"
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    period = models.CharField("Davr", max_length=10, choices=PERIOD_CHOICES, default=PERIOD_MONTH)
    started_at = models.DateTimeField("Boshlangan", default=timezone.now)
    expires_at = models.DateTimeField("Tugaydi")
    is_active = models.BooleanField("Faol", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Obuna"
        verbose_name_plural = "Obunalar"
        ordering = ["-created_at"]

    @property
    def is_current(self) -> bool:
        return self.is_active and self.expires_at > timezone.now()

    def __str__(self):
        return f"{self.user} — {self.plan.name} → {self.expires_at:%Y-%m-%d}"


class Payment(models.Model):
    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_CANCELED = "canceled"
    STATUS_FAILED = "failed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Kutilmoqda"),
        (STATUS_PAID, "To‘langan"),
        (STATUS_CANCELED, "Bekor qilingan"),
        (STATUS_FAILED, "Xatolik"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payments"
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="payments")
    subscription = models.ForeignKey(
        Subscription, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments"
    )
    amount_uzs = models.PositiveIntegerField("Summa (so‘m)")
    provider = models.CharField("To‘lov tizimi", max_length=30, default="manual")
    period = models.CharField("Davr", max_length=10, choices=Subscription.PERIOD_CHOICES, default="month")
    status = models.CharField("Holat", max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    external_id = models.CharField("Tashqi ID", max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    raw = models.JSONField("Qo‘shimcha ma’lumot", default=dict, blank=True)

    class Meta:
        verbose_name = "To‘lov"
        verbose_name_plural = "To‘lovlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.pk} {self.user} — {self.amount_uzs} so‘m ({self.get_status_display()})"
