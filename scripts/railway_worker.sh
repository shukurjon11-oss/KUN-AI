#!/usr/bin/env sh
# Railway "worker" servisi: Telegram bot (polling) + eslatma rejalashtiruvchisi.
set -e

cd /app/backend

echo "→ Baza kutilyapti..."
attempt=1
until python manage.py migrate --noinput; do
  if [ "$attempt" -ge 12 ]; then
    echo "Bazaga ulanib bo'lmadi (12 urinish)." >&2
    exit 1
  fi
  echo "  ... baza hali tayyor emas, 5 soniya kutamiz ($attempt/12)"
  attempt=$((attempt + 1))
  sleep 5
done

echo "→ Bot + rejalashtiruvchi..."
exec python manage.py run_worker --interval "${REMINDER_SCHEDULER_INTERVAL:-60}"
