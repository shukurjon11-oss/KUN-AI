from django.core.management.base import BaseCommand

from notifications.services import send_due_reminders


class Command(BaseCommand):
    help = "Muddati kelgan eslatmalar va hisobotlarni Telegram orqali yuboradi."

    def handle(self, *args, **options):
        counters = send_due_reminders()
        self.stdout.write(
            self.style.SUCCESS(
                "Yuborildi: "
                + ", ".join(f"{key}={value}" for key, value in counters.items())
            )
        )
