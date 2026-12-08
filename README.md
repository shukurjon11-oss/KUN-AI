# Kun AI 🌿

**Kun AI** — O‘zbekiston aholisi uchun o‘zbek tilida ishlaydigan, Telegram Mini App sifatida
ochiladigan sog‘lom turmush platformasi. Ovqatni rasm orqali tahlil qilish, kaloriya va
makroelementlar, suv, uyqu, mashqlar, hisobotlar, obunalar va AI suhbat yordamchisi — barchasi
haqiqiy backend va bazaga ulangan.

> Loyiha demo maket emas: barcha tugmalar API’ga murojaat qiladi, ma’lumotlar bazaga yoziladi,
> tarif limitlari serverda tekshiriladi.

---

## 1. Nima ishlaydi

- **Telegram bot (aiogram 3)** — telefon raqami, ism, familiya orqali ro‘yxatdan o‘tish,
  tasdiqlash, Mini App tugmasi, doimiy menyu.
- **Telegram Mini App autentifikatsiyasi** — `initData` HMAC imzosi backendda tekshiriladi,
  foydalanuvchi Telegram ID orqali aniqlanadi (qayta ro‘yxatdan o‘tish yo‘q).
- **Bosh sahifa** — kaloriya progress halqasi, suv, qadam, uyqu, bugungi ovqatlar, shaxsiy reja,
  ketma-ket kunlar (streak), 7 kunlik rivoj grafigi va bugungi ma’lumotga asoslangan shaxsiy tavsiya.
- **AI ovqat tahlili** — rasm yuklash, taom/porsiya/kaloriya/makrolarni aniqlash, ishonch darajasi,
  aniqlashtirish savoli, Saqlash / Qayta tahlil / Tahrirlash.
- **Qo‘lda kiritish** — 47 ta o‘zbek taomidan iborat baza (100 g qiymatlari) yoki o‘z qiymatingiz.
- **Suv nazorati** — +250/+500 ml, “Ichdim”, kunlik norma (vazn va faollikka qarab), yozuvlar.
- **Uyqu** — uxlash/uyg‘onish vaqti, sifat, haftalik grafik, tavsiyalar.
- **Mashqlar** — 32 ta mashq, 8 kategoriya, erkaklar/ayollar tavsiyasi, tayyorgarlik darajasi,
  mashg‘ulotni boshlash va tugatish, qadamlar.
- **Hisobotlar** — kunlik (bepul), haftalik va oylik (PRO/PRO+), Recharts grafiklari.
- **AI yordamchi** — faqat PRO/PRO+, profil konteksti, kunlik limit, suhbat tarixi.
- **Tariflar** — Free / Pro 29 900 / Pro+ 49 900, limitlar backendda, muddat tugasa Free’ga qaytish.
- **To‘lov moduli** — provayder abstraksiyasi: `manual` (sinov), `click`, `payme` (kalitlar bilan).
- **Aqlli eslatmalar** — suv, ovqat, mashq, uyqu, vazn, kunlik maslahat va hisobotlar Telegram orqali;
  tinch soatlar, aqlli rejim (orqada qolsa turtki), “jim turish”, takrorlanmaslik va to‘liq jadval.
- **Eslatmalar markazi** — keyingi eslatma, kunlik timeline, har bir vaqtni sozlash, yuborilgan
  xabarlar tarixi va sinov xabari.
- **Admin panel** — foydalanuvchilar, obunalar, to‘lovlar, AI tahlillari, statistika, bloklash,
  ommaviy xabar yuborish.
- **Ikkita til emas, bitta til** — barcha matnlar, xatolar va tugmalar o‘zbek tilida.

---

## 2. Texnologiyalar

| Qatlam | Texnologiya |
| --- | --- |
| Frontend | React 18, Vite 5, Tailwind CSS 3, JavaScript, Recharts, Lucide |
| Backend | Python 3.13, Django 5.2, Django REST Framework, SimpleJWT |
| Baza | PostgreSQL (production), SQLite (lokal qulaylik uchun zaxira) |
| Bot | aiogram 3, Telegram Bot API, Mini Apps SDK |
| AI | OpenAI-mos Chat Completions API (Vision + Chat), almashtiriladigan provayder |
| Rasmlar | AI yordamida yaratilgan original rasmlar, `frontend/public/assets/images` |

---

## 3. Loyiha tuzilishi

```
Kun Ai/
├── backend/
│   ├── config/              # settings, urls, wsgi/asgi
│   ├── common/              # AI klienti, xatolar, permission, seed buyrug‘i
│   ├── accounts/            # User, Profile, WeightEntry, Telegram auth
│   ├── nutrition/           # BMR/TDEE, makro, suv, uyqu, bepul tavsiyalar
│   ├── meals/               # ovqatlar, AI tahlil, oziq-ovqat bazasi
│   ├── workouts/            # mashqlar, dasturlar, sessiyalar, qadamlar
│   ├── hydration/           # suv yozuvlari
│   ├── sleep/               # uyqu yozuvlari va statistika
│   ├── reports/             # dashboard, kunlik/haftalik/oylik hisobotlar
│   ├── subscriptions/       # tariflar, obunalar, to‘lov provayderlari
│   ├── notifications/       # eslatma sozlamalari, yuborish, broadcast
│   ├── ai_assistant/        # premium suhbat
│   ├── telegram_bot/        # aiogram bot, runbot buyrug‘i
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/assets/       # logo va optimallashtirilgan rasmlar
│   └── src/
│       ├── components/      # UI primitivlari, pastki menyu
│       ├── pages/           # 10 sahifa
│       ├── layouts/
│       ├── hooks/
│       ├── services/        # API, Telegram
│       └── utils/
├── scripts/
│   ├── optimize_images.py
│   └── smoke_test.sh
└── README.md
```

---

## 4. Tez ishga tushirish

### 4.1. Backend

```bash
cd backend
python -m venv .venv
# Windows:
./.venv/Scripts/activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env       # Windows: copy .env.example .env
```

`.env` faylini to‘ldiring (kamida `DJANGO_SECRET_KEY`). PostgreSQL ishlatmasangiz,
`DATABASE_URL` bo‘sh qolsa lokal SQLite avtomatik ishlaydi.

```bash
python manage.py migrate
python manage.py seed_catalog      # tariflar, 47 ta taom, 32 ta mashq
python manage.py createsuperuser   # admin panel uchun
python manage.py runserver 127.0.0.1:8000
```

Eslatmalar va bot alohida jarayonlarda ishlaydi (ikkita qo‘shimcha terminal):

```bash
cd backend
python manage.py run_scheduler --interval 60   # eslatmalar dvigateli
python manage.py runbot                         # Telegram bot
```

Yoki Windows’da bitta buyruq bilan hammasini ishga tushirish:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_services.ps1
```

Backend: `http://127.0.0.1:8000/api/health/`
Admin: `http://127.0.0.1:8000/admin/`

### 4.2. Frontend

```bash
cd frontend
npm install
cp .env.example .env       # Windows: copy .env.example .env
npm run dev
```

Frontend: `http://127.0.0.1:5173/`

Vite `/api` va `/media` so‘rovlarini `127.0.0.1:8000` ga proxy qiladi.
Telegramdan tashqarida ochilganda `ALLOW_DEV_LOGIN=True` bo‘lsa demo akkaunt bilan
ishlaydi va UI’da **“Demo rejim”** belgisi ko‘rinadi.

### 4.3. Tekshirish

```bash
cd backend
python manage.py test accounts meals -v 1     # 22 ta test
bash ../scripts/smoke_test.sh                 # API oqimi (server ishlab turishi kerak)
```

---

## 5. PostgreSQL

```sql
CREATE DATABASE kunai;
CREATE USER kunai WITH PASSWORD 'kuchli-parol';
GRANT ALL PRIVILEGES ON DATABASE kunai TO kunai;
```

`backend/.env`:

```
DATABASE_URL=postgres://kunai:kuchli-parol@localhost:5432/kunai
```

Keyin `python manage.py migrate` va `python manage.py seed_catalog`.

> SQLite zaxirasi faqat lokal qulaylik uchun. Production’da PostgreSQL ishlating.

---

## 6. Telegram bot va Mini App

1. [@BotFather](https://t.me/BotFather) orqali bot yarating va tokenni oling.
2. Tokenni `backend/.env` ga yozing:
   ```
   TELEGRAM_BOT_TOKEN=123456:AA...
   TELEGRAM_MINI_APP_URL=https://kunai.example.uz
   ```
   `TELEGRAM_MINI_APP_URL` **HTTPS** bo‘lishi shart — Telegram `http://localhost` ni qabul qilmaydi.
3. Mini App domenini BotFather → **Bot Settings → Menu Button / Domain** orqali tasdiqlang.
4. Botni ishga tushiring:
   ```bash
   cd backend
   python manage.py runbot
   ```
5. Botda `/start` → telefon → ism → familiya → tasdiqlash. So‘ng “📱 Kun AI ilovasini ochish”.

Bot buyruqlari: `/holat`, `/eslatmalar`, `/suv 250`, `/vazn 82.5`, `/ilova`, `/profil`, `/yordam`.
Bot menyusidagi “🔔 Eslatmalar” bo‘limida har bir turkumni botning o‘zidan yoqish/o‘chirish,
“😴 1 soat jim” va sinov xabari mavjud. Suv eslatmalari bilan birga “💧 250 ml ichdim” tugmasi keladi —
bosilganda suv bazaga darhol yoziladi.

> `TELEGRAM_BOT_USERNAME` ni `.env` ga yozing (masalan `KunAIuz_bot`) — Mini App’dagi “Botni ochish”
> havolasi shu nomdan yasaladi.

Ro‘yxatdan o‘tish oqimi `backend/telegram_bot/bot.py`, imzo tekshirish
`backend/accounts/telegram_auth.py` da. `initData` imzosi HMAC-SHA256 bilan tekshiriladi,
`auth_date` 24 soatdan eski bo‘lsa rad etiladi. Bot tokeni hech qachon frontendga chiqmaydi.

Mini App’ni HTTPS’da joylashtirgach `TELEGRAM_MINI_APP_URL` ni o‘zgartiring va frontendni
qayta build qiling. Frontend API manzili: `VITE_API_URL=https://api.kunai.uz/api`.

---

## 7. AI sozlash

`backend/.env`:

```
AI_PROVIDER=openai-compatible
AI_API_KEY=sk-...
AI_BASE_URL=https://api.openai.com/v1
AI_VISION_MODEL=gpt-4o-mini
AI_CHAT_MODEL=gpt-4o-mini
```

Istalgan OpenAI-mos endpoint ishlaydi (OpenAI, OpenRouter, o‘z gateway’ingiz). Provayderni
almashtirish uchun faqat shu uchta qiymat o‘zgaradi — kod `backend/common/ai.py` da.

- **Kalit yo‘q bo‘lsa:** rasm tahlili 503 qaytaradi, UI sozlash yo‘riqnomasi va **qo‘lda kiritish**
  variantini ko‘rsatadi. Boshqa funksiyalar ishlashda davom etadi.
- **Xarajat nazorati:** tarif bo‘yicha kunlik tahlil limiti, suhbat limiti, `AI_TIMEOUT_SECONDS`,
  `max_tokens`, DRF throttle (`analyze`, `chat`).
- **Xavfsizlik:** tibbiy tashxis qo‘ymaslik va shifokorga yo‘naltirish promptda belgilangan.

---

## 8. Tariflar va to‘lovlar

| Imkoniyat | Free | Pro — 29 900 | Pro+ — 49 900 |
| --- | --- | --- | --- |
| Kunlik rasm tahlili | 1 | 3 | 7 |
| AI suhbat | — | 50 xabar/kun | 200 xabar/kun |
| Haftalik/oylik hisobot | — | ✓ | ✓ |
| Kengaytirilgan statistika | — | — | ✓ |

Limitlar bazadagi `Plan` yozuvlarida (admin panelda tahrirlanadi) va har so‘rovda serverda
tekshiriladi. Obuna muddati tugasa `get_plan_for_user()` avtomatik Free qaytaradi.

To‘lov provayderi `PAYMENT_PROVIDER` bilan tanlanadi:

- `manual` — sinov rejimi, `ALLOW_TEST_PAYMENTS=True` bo‘lsa darhol tasdiqlanadi.
- `click` — `CLICK_MERCHANT_ID`, `CLICK_SERVICE_ID`, `CLICK_SECRET_KEY` kerak.
- `payme` — `PAYME_MERCHANT_ID`, `PAYME_SECRET_KEY` kerak.

Yangi provayder qo‘shish: `backend/subscriptions/providers.py` da `BasePaymentProvider` ni
meros qilib oling va `PROVIDERS` ga qo‘shing. Click/Payme uchun to‘lov natijasini qabul
qiluvchi webhook endpoint keyingi bosqichda qo‘shiladi (hozir checkout havolasi qaytariladi).

---

## 9. Eslatmalar va aqlli jadval

`notifications` ilovasi Telegram Bot API orqali yuboradi. Har bir xabar `NotificationLog`
orqali de-duplikatsiya qilinadi — bir eslatma hech qachon ikki marta ketmaydi.

### 9.1. Doimiy rejalashtiruvchi (tavsiya etiladi)

```bash
cd backend
python manage.py run_scheduler --interval 60
```

Jarayon har 60 sekundda tekshiradi, xatolik bo‘lsa ham to‘xtamaydi, har bir foydalanuvchini
ahamiyatga oladi. Ishlab chiqarishda systemd/supervisor ostida doimiy ishlatiladi.

**Linux — systemd:**

```ini
[Unit]
Description=Kun AI reminders
After=network.target

[Service]
WorkingDirectory=/srv/kunai/backend
ExecStart=/srv/kunai/backend/.venv/bin/python manage.py run_scheduler
Restart=always
Environment=DJANGO_SETTINGS_MODULE=config.settings

[Install]
WantedBy=multi-user.target
```

**Windows Task Scheduler:** dastur sifatida
`C:\...\backend\.venv\Scripts\python.exe`, argument: `manage.py run_scheduler --interval 60`,
ish papkasi: `C:\...\backend`, “Restart on failure” yoqilgan bo‘lsin.

Bir martalik tekshiruv (cron/CM) uchun:

```bash
python manage.py send_reminders
```

### 9.2. Nima yuboriladi

| Eslatma | Sukut vaqt | Izoh |
| --- | --- | --- |
| Suv | 08:00–22:00, har 2 soat | Aqlli rejim: jadvaldan orqada qolsangiz qo‘shimcha turtki |
| Nonushta / tushlik / kechki ovqat | 08:00 / 13:00 / 19:00 | Faqat o‘sha ovqat hali qayd etilmagan bo‘lsa |
| Mashq | 18:00 | Kun davomida mashq bo‘lmasa |
| Uyqu | 22:30 | 7–9 soat tavsiya bilan |
| Kunlik maslahat | 12:30 | 16 ta foydali odatdan navbat bilan |
| Vazn o‘lchovi | Dushanba 08:00 | Haftada bir marta |
| Kunlik hisobot | 21:30 | Kaloriya, suv, qadam, uyqu, streak |
| Haftalik hisobot | Yakshanba 20:00 | 7 kunlik dinamika |

Har bir vaqtni foydalanuvchi **Eslatmalar markazi** (`/reminders`) sahifasida o‘zgartiradi.
Tinch soatlarda (sukut 23:00–07:00) suv, ovqat, mashq va maslahat yuborilmaydi.
“Jim turish” 30 daqiqadan 24 soatgacha eslatmalarni to‘xtatadi.

Botda `/eslatmalar` orqali asosiy turkumlarni yoqish/o‘chirish, `/holat` orqali bugungi
ko‘rsatkichlarni ko‘rish, `/suv 250` va `/vazn 82.5` orqali ma’lumot qo‘shish mumkin.

---

## 10. API qisqacha

| Metod | Yo‘l | Izoh |
| --- | --- | --- |
| POST | `/api/accounts/auth/telegram/` | initData → JWT |
| POST | `/api/accounts/auth/refresh/` | access token yangilash |
| GET/PATCH | `/api/accounts/profile/` | profil va maqsadlar |
| POST | `/api/accounts/onboarding/` | birinchi sozlash |
| GET | `/api/nutrition/targets/` | kaloriya, makro, suv, uyqu |
| GET | `/api/nutrition/recommendations/` | bepul shaxsiy reja |
| POST | `/api/meals/analyze/` | rasm tahlili (limit tekshiriladi) |
| POST | `/api/meals/save-analysis/` | tahlilni saqlash |
| GET/POST | `/api/meals/entries/` | ovqatlar (qo‘lda kiritish) |
| GET | `/api/meals/foods/?q=` | oziq-ovqat bazasi |
| GET/POST | `/api/hydration/today/`, `/logs/` | suv |
| GET/POST | `/api/sleep/logs/` | uyqu |
| GET | `/api/workouts/plan/` | mashq dasturi |
| POST | `/api/workouts/sessions/<id>/finish/` | mashg‘ulotni tugatish |
| GET | `/api/reports/dashboard/` | bosh sahifa |
| GET | `/api/reports/weekly/` | PRO+ talab qiladi |
| GET | `/api/subscriptions/plans/` | tariflar |
| POST | `/api/subscriptions/checkout/` | to‘lov yaratish |
| GET/PATCH | `/api/notifications/settings/` | eslatma vaqtlari va turkumlari |
| GET | `/api/notifications/overview/` | eslatmalar markazi (jadval, tarix, holat) |
| POST | `/api/notifications/test/` | Telegramga sinov xabari |
| POST | `/api/notifications/snooze/` | 30 daqiqa–24 soat jim turish |
| GET/POST | `/api/notifications/inbox/`, `/inbox/read/` | yuborilgan xabarlar tarixi |
| POST | `/api/ai/chat/` | faqat PRO/PRO+ |

Barcha xatolar bir xil shaklda: `{"detail": "o‘zbekcha xabar", "errors": {...}}`.

---

## 11. Xavfsizlik

- Bot tokeni, AI kaliti va to‘lov kalitlari faqat `backend/.env` da; `.env` `.gitignore` da.
- Telegram `initData` imzosi backendda HMAC orqali tekshiriladi.
- Har bir foydalanuvchi faqat o‘z yozuvlarini ko‘radi (queryset `request.user` bo‘yicha).
- Bloklangan foydalanuvchi API’ga kira olmaydi (`IsNotBlocked`).
- DRF throttle: `auth`, `analyze`, `chat`, umumiy limitlar.
- Rasm hajmi va formati serverda tekshiriladi (JPG/PNG/WEBP, 8 MB).
- Admin panel Django authentication bilan; production’da HTTPS va kuchli parol.
- AI limitlari va premium tekshiruvi faqat serverda — frontend tugmasi bilan chetlab o‘tib bo‘lmaydi.

### Production checklist

```
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=<uzun tasodifiy>
DJANGO_ALLOWED_HOSTS=api.kunai.uz
ALLOW_DEV_LOGIN=False
ALLOW_TEST_PAYMENTS=False
DATABASE_URL=postgres://...
CORS_ALLOWED_ORIGINS=https://kunai.uz
```

```bash
python manage.py collectstatic --noinput
gunicorn config.wsgi:application -b 127.0.0.1:8000   # Linux
# yoki: uvicorn config.asgi:application --host 127.0.0.1 --port 8000
```

Nginx orqali `/media` va `/static` ni uzating, HTTPS majburiy.

---

## 12. Demo rejim va ma’lumotlar

- Brauzerda Telegram bo‘lmasa va `ALLOW_DEV_LOGIN=True` bo‘lsa, `demo` akkaunti yaratiladi.
  UI’da **“Demo rejim”** yorlig‘i turadi.
- **Soxta foydalanuvchilar yoki soxta statistika seed qilinmaydi.** `seed_catalog` faqat
  tariflar, taom bazasi va mashqlar katalogini yaratadi.
- AI natijalari har doim “taxminiy” deb belgilanadi; vazn o‘zgarishi faqat haqiqiy o‘lchovlardan
  hisoblanadi.

---

## 13. Ma’lum cheklovlar

- Oddiy `runserver` faqat ishlab chiqish uchun.
- Click/Payme uchun tayyor webhook endpoint hali yo‘q — checkout havolasi qaytariladi, natijani
  qabul qilish uchun provayder hujjatiga mos endpoint qo‘shish kerak.
- AI porsiya va kaloriyani aniq bilmasligi mumkin; ishonch darajasi past bo‘lsa foydalanuvchidan
  aniqlashtirish so‘raladi.
- Eslatmalar uchun `run_scheduler` jarayoni doimiy ishlashi kerak (systemd / Task Scheduler / `scripts/start_services.ps1`).
- Telegram Mini App tugmasi faqat **HTTPS** manzilda paydo bo‘ladi. Lokal `http://localhost:5173`
  bilan bot ishlaydi (holat, suv, vazn, eslatmalar), lekin Mini App tugmasi o‘rniga havola matni ko‘rsatiladi.
- Haftalik/oylik hisobotlar PRO/PRO+ tarifida; kunlik bepul.

---

## 14. Rasm manbalari

Barcha rasmlar loyiha uchun AI yordamida yaratilgan va `frontend/public/assets/images` da
saqlanadi (`scripts/optimize_images.py` bilan siqilgan). Tashqi rasm havolalariga bog‘liqlik yo‘q.

---

## 15. Railway’ga joylashtirish (HTTPS)

Loyiha **bitta Docker image** ichida yig‘iladi: Django (gunicorn) + Mini App’ning build qilingan
React fayllari (`backend/static/app`). Frontend **shu domenning o‘zidan** uzatiladi — alohida
domen, CORS va ikkinchi servis kerak emas.

### 15.1. Servislar (bitta Railway loyihasi ichida)

| Servis | Vazifasi | Sozlama |
| --- | --- | --- |
| `web` | Django API + Mini App | Standart `Dockerfile` `CMD` (`scripts/railway_entry.sh`, rol = web) |
| `worker` | Telegram bot (polling) + eslatma rejalashtiruvchisi | **Bir xil image**, faqat `SERVICE_ROLE=worker` env beriladi |
| `Postgres` | baza | Railway plagin, `DATABASE_URL` ni o‘zi beradi |

Image ichida bitta dispatcher bor: `scripts/railway_entry.sh` `SERVICE_ROLE` ga qarab
`railway_web.sh` yoki `railway_worker.sh` ni ishga tushiradi. Shu sababli `worker` uchun
alohida start command yozish shart emas — faqat `SERVICE_ROLE=worker` qo‘shiladi.

`web` servisiga **Volume** ulang: mount path `/app/backend/media` (ovqat rasmlari redeploy’da
yo‘qolmasligi uchun).

### 15.2. `web` va `worker` uchun muhit o‘zgaruvchilari

```
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=<uzun-tasodifiy-kalit>
TELEGRAM_BOT_TOKEN=<bot-token>
TELEGRAM_BOT_USERNAME=KunAIuz_bot
TELEGRAM_MINI_APP_URL=https://<web-servis-domeni>
ALLOW_DEV_LOGIN=False
ALLOW_TEST_PAYMENTS=False
REMINDER_SCHEDULER_INTERVAL=60
AI_API_KEY=<bo‘sh bo‘lsa rasm tahlili 503 qaytaradi>
```

`worker` servisiga qo‘shimcha ravishda **`SERVICE_ROLE=worker`** yoziladi.

`DATABASE_URL` va `RAILWAY_PUBLIC_DOMAIN` Railway tomonidan avtomatik beriladi —
`DJANGO_ALLOWED_HOSTS` ni qo‘lda yozish shart emas.

### 15.3. Deploy

```bash
npm i -g @railway/cli      # yoki: winget install Railway.RailwayCLI
railway login
railway init --name kun-ai                 # yangi loyiha + papkani bog‘lash
railway add --database postgres            # baza
railway add --service web                  # asosiy servis
railway service link web
railway variable set -s web SERVICE_ROLE=web DJANGO_DEBUG=False ...
railway volume add -m /app/backend/media   # rasm fayllari uchun
railway domain                             # HTTPS domen (RAILWAY_PUBLIC_DOMAIN)
railway up -s web -y                       # Docker image yig‘ilib, deploy bo‘ladi

railway add --service worker               # bot + scheduler
railway variable set -s worker SERVICE_ROLE=worker ...   # web env'i + rol
railway up -s worker -y
```

> `railway variable set` da `${{Postgres.DATABASE_URL}}` yozilsa, baza havolasi avtomatik
> ulanadi. Windows Git Bash'da `/app/...` yo‘llari buzilmasligi uchun buyruq oldiga
> `MSYS2_ARG_CONV_EXCL='*'` qo‘yiladi.

Railway `Dockerfile` ni o‘zi topadi. Deploy tugagach **Settings → Networking → Generate Domain**
orfqali HTTPS domen olinadi (`https://kun-ai-production.up.railway.app`).

### 15.4. Domen va BotFather

1. `TELEGRAM_MINI_APP_URL` ga Railway domenini yozing (`https://...up.railway.app`) — servis qayta ishga tushadi.
2. [@BotFather](https://t.me/BotFather) → `/setmenubutton` → bot → shu HTTPS havola.
3. Botni tekshirish: `/start` → “📱 Kun AI ilovasini ochish” tugmasi paydo bo‘ladi.

> Railway domeni bilan Mini App ishlaydi. O‘z domeningiz (masalan `kunai.uz`) bo‘lsa,
> Custom Domain qo‘shib, `TELEGRAM_MINI_APP_URL` ni yangilang.

### 15.5. Tekshirish

```bash
curl https://<domen>/api/health/     # {"status": "ok"}
curl -I https://<domen>/             # 200, text/html (Mini App)
```

`web` servisining logida `Migratsiyalar → Katalog → Static → Gunicorn` qatorlari ko‘rinadi,
`worker` logida `Rejalashtiruvchi ishga tushdi` va `Run polling for bot`.
