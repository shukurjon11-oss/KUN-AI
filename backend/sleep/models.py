from django.conf import settings
from django.db import models
from django.utils import timezone


class SleepLog(models.Model):
    QUALITY_CHOICES = [
        (1, "Juda yomon"),
        (2, "Yomon"),
        (3, "O‘rtacha"),
        (4, "Yaxshi"),
        (5, "Ajoyib"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sleep_logs"
    )
    date = models.DateField("Sana", default=timezone.localdate, db_index=True)
    bedtime = models.DateTimeField("Uxlash vaqti")
    wake_time = models.DateTimeField("Uyg‘onish vaqti")
    duration_hours = models.DecimalField(
        "Davomiylik (soat)", max_digits=4, decimal_places=1, default=0
    )
    quality = models.PositiveSmallIntegerField("Sifat", choices=QUALITY_CHOICES, default=3)
    note = models.CharField("Izoh", max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Uyqu yozuvi"
        verbose_name_plural = "Uyqu yozuvlari"
        ordering = ["-date", "-bedtime"]
        constraints = [
            models.UniqueConstraint(fields=["user", "date"], name="unique_sleep_per_day")
        ]

    def save(self, *args, **kwargs):
        if self.bedtime and self.wake_time:
            seconds = (self.wake_time - self.bedtime).total_seconds()
            self.duration_hours = round(max(0, seconds) / 3600, 1)
            self.date = timezone.localtime(self.wake_time).date()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} — {self.duration_hours} soat ({self.date})"
