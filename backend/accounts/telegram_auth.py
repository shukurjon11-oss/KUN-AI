"""Telegram Mini App `initData` verification.

Official algorithm:
https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app

The bot token never leaves the backend; only the HMAC result is used.
"""
import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


class InitDataError(ValueError):
    """Raised when initData is missing, forged or expired."""


def _build_data_check_string(pairs: list[tuple[str, str]]) -> str:
    return "\n".join(f"{key}={value}" for key, value in sorted(pairs) if key != "hash")


def validate_init_data(init_data: str, bot_token: str, max_age_seconds: int = 86400) -> dict:
    if not init_data:
        raise InitDataError("Telegram ma’lumotlari topilmadi.")
    if not bot_token:
        raise InitDataError("Telegram bot tokeni sozlanmagan.")

    try:
        pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=False)
        data = dict(pairs)
    except ValueError as exc:
        raise InitDataError("Telegram ma’lumotlari noto‘g‘ri formatda.") from exc

    received_hash = data.get("hash", "")
    if not received_hash:
        raise InitDataError("Telegram imzosi topilmadi.")

    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calculated = hmac.new(
        secret_key, _build_data_check_string(pairs).encode(), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(calculated, received_hash):
        raise InitDataError("Telegram imzosi tasdiqlanmadi.")

    try:
        auth_date = int(data.get("auth_date", "0"))
    except ValueError as exc:
        raise InitDataError("Telegram imzo vaqti noto‘g‘ri.") from exc

    if auth_date <= 0 or time.time() - auth_date > max_age_seconds:
        raise InitDataError("Telegram seansi muddati tugagan. Ilovani qayta oching.")

    raw_user = data.get("user")
    if not raw_user:
        raise InitDataError("Foydalanuvchi ma’lumotlari topilmadi.")
    try:
        user = json.loads(raw_user)
    except json.JSONDecodeError as exc:
        raise InitDataError("Foydalanuvchi ma’lumotlari noto‘g‘ri.") from exc

    if not isinstance(user, dict) or not user.get("id"):
        raise InitDataError("Foydalanuvchi identifikatori topilmadi.")

    return {"user": user, "auth_date": auth_date, "start_param": data.get("start_param", "")}
