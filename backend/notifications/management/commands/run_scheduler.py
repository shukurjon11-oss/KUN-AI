"""Har daqiqada eslatmalarni tekshiruvchi uzoq muddatli jarayon.

Ishga tushirish (lokal):
    python manage.py run_scheduler

Ishlab chiqarishda systemd / supervisor / Task Scheduler orqali doimiy
ishlatiladi. `send_reminders` bir martalik tekshiruv uchun qoldirilgan.
"""
import time
from datetime import datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from notifications.services import send_due_reminders


class Command(BaseCommand):
    help = "Kun AI eslatmalarini doimiy ravishda, har daqiqada tekshiradi."

    def add_arguments(self, parser):
        parser.add_argument("--interval", type=int, default=60, help="Tekshiruv oralig‘i (sekund)")
        parser.add_argument("--once", action="store_true", help="Bir marta tekshirib chiqish")
        parser.add_argument("--quiet", action="store_true", help="Har tekshiruvda hisobot chiqarmaslik")

    def handle(self, *args, **options):
        interval = max(20, options["interval"])
        quiet = options["quiet"]

        if options["once"]:
            counters = send_due_reminders()
            self.stdout.write(self.style.SUCCESS(self._format(counters)))
            return

        self.stdout.write(
            self.style.SUCCESS(
                f"Kun AI rejalashtiruvchisi ishga tushdi — har {interval} sekundda tekshiradi."
            )
        )
        try:
            while True:
                started = time.monotonic()
                stamp = timezone.localtime().strftime("%H:%M:%S")
                try:
                    counters = send_due_reminders()
                except Exception as exc:  # tsikl hech qachon to‘xtamasligi kerak
                    self.stderr.write(f"[{stamp}] Xatolik: {exc}")
                else:
                    if not quiet and any(counters.values()):
                        self.stdout.write(f"[{stamp}] {self._format(counters)}")
                elapsed = time.monotonic() - started
                time.sleep(max(1, interval - elapsed))
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING("Rejalashtiruvchi to‘xtatildi."))

    @staticmethod
    def _format(counters: dict) -> str:
        stamp = timezone.localtime().strftime("%Y-%m-%d %H:%M")
        details = ", ".join(f"{key}={value}" for key, value in counters.items() if value)
        return f"{stamp} — yuborildi: {details or 'yangi eslatma yo‘q'}"
