"""Telegram bot (polling) va eslatma rejalashtiruvchisini bitta jarayonda ishga tushiradi.

Railway'dagi "worker" servisi shu buyruqni bajaradi — bitta jarayon, ikkita vazifa:

    python manage.py run_worker --interval 60

Rejalashtiruvchi alohida oqimda (thread) ishlaydi, bot esa asosiy oqimda.
Bot uzilsa 10 sekunddan keyin o'zi qayta ulanadi.
"""
import asyncio
import threading
import time

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from django.utils import timezone

from notifications.services import send_due_reminders


class Command(BaseCommand):
    help = "Telegram bot (polling) va eslatmalar rejalashtiruvchisini birga ishga tushiradi."

    def add_arguments(self, parser):
        parser.add_argument("--interval", type=int, default=60, help="Tekshiruv oralig‘i (sekund)")

    def handle(self, *args, **options):
        interval = max(20, options["interval"])

        scheduler = threading.Thread(
            target=self._scheduler_loop,
            args=(interval,),
            daemon=True,
            name="kunai-scheduler",
        )
        scheduler.start()
        self.stdout.write(
            self.style.SUCCESS(
                f"Rejalashtiruvchi ishga tushdi — har {interval} sekundda tekshiradi."
            )
        )

        if not settings.TELEGRAM_BOT_TOKEN:
            self.stdout.write(
                self.style.WARNING(
                    "TELEGRAM_BOT_TOKEN bo‘sh — faqat rejalashtiruvchi ishlaydi."
                )
            )
            while True:
                time.sleep(3600)

        self._bot_loop()

    # ------------------------------------------------------------------
    def _scheduler_loop(self, interval: int) -> None:
        while True:
            started = time.monotonic()
            stamp = timezone.localtime().strftime("%H:%M:%S")
            close_old_connections()
            try:
                counters = send_due_reminders()
                if any(counters.values()):
                    details = ", ".join(f"{key}={value}" for key, value in counters.items() if value)
                    self.stdout.write(f"[{stamp}] yuborildi: {details}")
            except Exception as exc:  # oqim hech qachon to‘xtamasligi kerak
                self.stderr.write(f"[{stamp}] eslatma xatosi: {exc}")
            close_old_connections()
            elapsed = time.monotonic() - started
            time.sleep(max(1, interval - elapsed))

    # ------------------------------------------------------------------
    def _bot_loop(self) -> None:
        from telegram_bot.bot import main as bot_main

        while True:
            try:
                asyncio.run(bot_main())
            except KeyboardInterrupt:
                self.stdout.write(self.style.WARNING("Bot to‘xtatildi."))
                return
            except Exception as exc:
                self.stderr.write(f"Bot uzildi: {exc} — 10 sekunddan keyin qayta urinamiz.")
                time.sleep(10)
            else:
                self.stderr.write("Bot to‘xtadi — 10 sekunddan keyin qayta urinamiz.")
                time.sleep(10)
