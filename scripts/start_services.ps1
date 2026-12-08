# Kun AI — barcha lokal xizmatlarni ishga tushirish (Windows PowerShell).
# Ishlatish:
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_services.ps1
# Har bir xizmat alohida oynada ochiladi; to'xtatish uchun oynani yoping.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$python = Join-Path $backend ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "Python virtual muhiti topilmadi: $python" -ForegroundColor Red
    Write-Host "Avval: cd backend; python -m venv .venv; ./.venv/Scripts/activate; pip install -r requirements.txt"
    exit 1
}

if (-not (Test-Path (Join-Path $backend ".env"))) {
    Write-Host "backend/.env topilmadi. .env.example dan nusxa oling va to'ldiring." -ForegroundColor Yellow
}

$env:DJANGO_SETTINGS_MODULE = "config.settings"
$env:PYTHONIOENCODING = "utf-8"

Write-Host "1/4  Backend server (127.0.0.1:8000)..." -ForegroundColor Green
Start-Process -FilePath $python `
    -ArgumentList "manage.py", "runserver", "127.0.0.1:8000", "--noreload" `
    -WorkingDirectory $backend `
    -RedirectStandardOutput (Join-Path $root "backend.log") `
    -RedirectStandardError (Join-Path $root "backend.err.log")

Start-Sleep -Seconds 3

Write-Host "2/4  Eslatmalar rejalashtiruvchisi..." -ForegroundColor Green
Start-Process -FilePath $python `
    -ArgumentList "manage.py", "run_scheduler", "--interval", "60" `
    -WorkingDirectory $backend `
    -RedirectStandardOutput (Join-Path $root "scheduler.log") `
    -RedirectStandardError (Join-Path $root "scheduler.err.log")

Write-Host "3/4  Telegram bot (polling)..." -ForegroundColor Green
Start-Process -FilePath $python `
    -ArgumentList "manage.py", "runbot" `
    -WorkingDirectory $backend `
    -RedirectStandardOutput (Join-Path $root "bot.log") `
    -RedirectStandardError (Join-Path $root "bot.err.log")

Write-Host "4/4  Frontend (127.0.0.1:5173)..." -ForegroundColor Green
Start-Process -FilePath "cmd.exe" `
    -ArgumentList "/c", "npm", "run", "dev" `
    -WorkingDirectory $frontend `
    -RedirectStandardOutput (Join-Path $root "frontend.log") `
    -RedirectStandardError (Join-Path $root "frontend.err.log")

Write-Host ""
Write-Host "Tayyor:" -ForegroundColor Cyan
Write-Host "  Ilova:   http://127.0.0.1:5173"
Write-Host "  API:     http://127.0.0.1:8000/api/health/"
Write-Host "  Admin:   http://127.0.0.1:8000/admin/"
Write-Host "  Bot:     https://t.me/KunAIuz_bot"
Write-Host ""
Write-Host "Loglar: backend.log, scheduler.log, bot.log, frontend.log"
