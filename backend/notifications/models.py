from datetime import time

from django.conf import settings
from django.db import models
from django.utils import timezone


class ReminderSettings(models.Model):
    """Har bir foydalanuvchi uchun eslatma jadvali.

    Vaqtlar foydalanuvchining vaqt zonasida (TIME_ZONE) saqlanadi. Dvigatel
    har daqiqada ishlaydi va faqat haqiqiy vaqtda, takrorlanmasdan yuboradi.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reminders"
    )

    # Umumiy
    smart_enabled = models.BooleanField(
        "Aqlli rejim", default=True,
        help_text="Jadvaldan orqada qolsangiz qo‘shimcha eslatadi, oldinda bo‘lsangiz jim turadi.",
    )
    quiet_hours_enabled = models.BooleanField("Tinch soatlar", default=True)
    quiet_start = models.TimeField("Tinch soat boshlanishi", default=time(23, 0))
    quiet_end = models.TimeField("Tinch soat tugashi", default=time(7, 0))

    # Suv
    water_enabled = models.BooleanField("Suv eslatmalari", default=True)
    water_interval_minutes = models.PositiveSmallIntegerField("Suv oralig‘i (daqiqa)", default=120)
    water_start = models.TimeField("Boshlanish vaqti", default=time(8, 0))
    water_end = models.TimeField("Tugash vaqti", default=time(22, 0))

    # Ovqatlanish
    meals_enabled = models.BooleanField("Ovqatlanish eslatmalari", default=True)
    breakfast_time = models.TimeField("Nonushta", default=time(8, 0))
    lunch_time = models.TimeField("Tushlik", default=time(13, 0))
    dinner_time = models.TimeField("Kechki ovqat", default=time(19, 0))

    # Mashq va uyqu
    workout_enabled = models.BooleanField("Mashq eslatmalari", default=True)
    workout_time = models.TimeField("Mashq vaqti", default=time(18, 0))

    sleep_enabled = models.BooleanField("Uyqu eslatmalari", default=True)
    sleep_time = models.TimeField("Uxlash vaqti", default=time(22, 30))

    # Hisobotlar
    daily_report_enabled = models.BooleanField("Kunlik hisobot", default=True)
    daily_report_time = models.TimeField("Kunlik hisobot vaqti", default=time(21, 30))
    weekly_report_enabled = models.BooleanField("Haftalik hisobot", default=True)
    weekly_report_day = models.PositiveSmallIntegerField(
        "Haftalik hisobot kuni", default=6, choices=list(zip(range(7), ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"]))
    )
    weekly_report_time = models.TimeField("Haftalik hisobot vaqti", default=time(20, 0))

    # Qo‘shimcha
    tips_enabled = models.BooleanField("Kunlik maslahat", default=True)
    tip_time = models.TimeField("Maslahat vaqti", default=time(12, 30))

    weight_enabled = models.BooleanField("Vazn o‘lchovi eslatmasi", default=True)
    weight_day = models.PositiveSmallIntegerField(
        "Vazn o‘lchovi kuni", default=0, choices=list(zip(range(7), ["Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba", "Yakshanba"]))
    )
    weight_time = models.TimeField("Vazn o‘lchovi vaqti", default=time(8, 0))

    # Vaqtinchalik jim turish
    snooze_until = models.DateTimeField("Jim turish tugashi", null=True, blank=True)
    snooze_kind = models.CharField("Jim turish turi", max_length=20, blank=True)
    last_reminder_at = models.DateTimeField("Oxirgi eslatma", null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Eslatma sozlamalari"
        verbose_name_plural = "Eslatma sozlamalari"

    def __str__(self):
        return f"Eslatmalar: {self.user}"

    def is_snoozed(self, now=None) -> bool:
        if not self.snooze_until:
            return False
        now = now or timezone.now()
        return self.snooze_until > now

    def in_quiet_hours(self, now_time) -> bool:
        if not self.quiet_hours_enabled:
            return False
        start = self.quiet_start.hour * 60 + self.quiet_start.minute
        end = self.quiet_end.hour * 60 + self.quiet_end.minute
        current = now_time.hour * 60 + now_time.minute
        if start == end:
            return False
        if start < end:
            return start <= current < end
        return current >= start or current < end


class NotificationLog(models.Model):
    STATUS_SENT = "sent"
    STATUS_FAILED = "failed"
    STATUS_CHOICES = [(STATUS_SENT, "Yuborilgan"), (STATUS_FAILED, "Xatolik")]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_logs"
    )
    kind = models.CharField("Turi", max_length=30)
    dedupe_key = models.CharField("Takrorlanmas kalit", max_length=140, unique=True)
    title = models.CharField("Sarlavha", max_length=140, blank=True)
    body = models.TextField("Matn", blank=True)
    status = models.CharField("Holat", max_length=10, choices=STATUS_CHOICES)
    error = models.CharField("Xatolik", max_length=300, blank=True)
    is_read = models.BooleanField("O‘qilgan", default=False)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Bildirishnoma jurnali"
        verbose_name_plural = "Bildirishnoma jurnali"
        ordering = ["-sent_at"]
        indexes = [models.Index(fields=["user", "kind", "sent_at"])]

    def __str__(self):
        return f"{self.dedupe_key} — {self.status}"


class Broadcast(models.Model):
    AUDIENCE_ALL = "all"
    AUDIENCE_FREE = "free"
    AUDIENCE_PAID = "paid"
    AUDIENCE_CHOICES = [
        (AUDIENCE_ALL, "Barcha foydalanuvchilar"),
        (AUDIENCE_FREE, "Free foydalanuvchilar"),
        (AUDIENCE_PAID, "Pro / Pro+ foydalanuvchilar"),
    ]

    title = models.CharField("Sarlavha", max_length=120)
    message = models.TextField("Xabar")
    audience = models.CharField("Auditoriya", max_length=10, choices=AUDIENCE_CHOICES, default="all")
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField("Yuborilgan", null=True, blank=True)
    recipients_count = models.PositiveIntegerField("Qabul qiluvchilar", default=0)

    class Meta:
        verbose_name = "Ommaviy xabar"
        verbose_name_plural = "Ommaviy xabarlar"
        ordering = ["-created_at"]

    @property
    def is_sent(self):
        return self.sent_at is not None

    def __str__(self):
        return self.title
