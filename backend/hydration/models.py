from django.conf import settings
from django.db import models
from django.utils import timezone


class WaterLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="water_logs"
    )
    amount_ml = models.PositiveIntegerField("Miqdor (ml)")
    logged_at = models.DateTimeField("Vaqt", default=timezone.now)
    date = models.DateField("Sana", default=timezone.localdate, db_index=True)

    class Meta:
        verbose_name = "Suv yozuvi"
        verbose_name_plural = "Suv yozuvlari"
        ordering = ["-logged_at"]

    def save(self, *args, **kwargs):
        if self.logged_at:
            self.date = timezone.localtime(self.logged_at).date()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} — {self.amount_ml} ml"
