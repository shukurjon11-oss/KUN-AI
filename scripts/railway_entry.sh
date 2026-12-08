#!/usr/bin/env sh
# Bitta image ichida ikkita rol:
#   SERVICE_ROLE=web     → Django API + Mini App (sukut)
#   SERVICE_ROLE=worker  → Telegram bot (polling) + eslatma rejalashtiruvchisi
set -e

case "${SERVICE_ROLE:-web}" in
  worker)
    exec sh /app/scripts/railway_worker.sh
    ;;
  web|*)
    exec sh /app/scripts/railway_web.sh
    ;;
esac
