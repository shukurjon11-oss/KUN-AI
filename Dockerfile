# Kun AI — bitta image: Django (gunicorn) + Mini App'ning yig'ilgan React fayllari.
# Railway Dockerfile'ni o'zi topadi (builder: Dockerfile).

# ---------- 1) Frontend (React + Vite) ----------
FROM node:22-alpine AS frontend
WORKDIR /build
COPY frontend/package.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
# VITE_API_URL berilmasa, frontend /api (shu domen) ga murojaat qiladi.
RUN npm run build

# ---------- 2) Backend (Django + gunicorn) ----------
FROM python:3.13-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_SETTINGS_MODULE=config.settings

WORKDIR /app
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ ./backend/
COPY --from=frontend /build/dist ./backend/static/app
COPY scripts/ ./scripts/
RUN chmod +x /app/scripts/railway_web.sh /app/scripts/railway_worker.sh /app/scripts/railway_entry.sh

WORKDIR /app/backend
EXPOSE 8000

# Bitta image, ikkita rol: SERVICE_ROLE=worker bo'lsa bot + scheduler ishga tushadi.
# Worker servisiga faqat shu env beriladi — boshqa Dockerfile kerak emas.
CMD ["sh", "/app/scripts/railway_entry.sh"]
