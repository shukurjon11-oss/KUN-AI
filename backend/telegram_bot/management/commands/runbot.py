import asyncio

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Kun AI Telegram botini polling rejimida ishga tushiradi."

    def handle(self, *args, **options):
        from telegram_bot.bot import main

        try:
            asyncio.run(main())
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING("Bot to‘xtatildi."))
