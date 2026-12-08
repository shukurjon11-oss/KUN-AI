"""Uzbek-language API error envelope.

Every error returned by the API keeps a single shape:
    {"detail": "...", "errors": {...}}
"""
from rest_framework.exceptions import Throttled, ValidationError
from rest_framework.views import exception_handler

UZ_MESSAGES = {
    "Authentication credentials were not provided.": "Avtorizatsiya talab qilinadi. Iltimos, qayta kiring.",
    "Given token not valid for any token type": "Kirish muddati tugagan. Iltimos, qayta kiring.",
    "Token is invalid or expired": "Kirish muddati tugagan. Iltimos, qayta kiring.",
    "You do not have permission to perform this action.": "Bu amalni bajarishga ruxsatingiz yo‘q.",
    "Not found.": "Ma’lumot topilmadi.",
    "Method \"GET\" not allowed.": "Bu so‘rov usuli qo‘llab-quvvatlanmaydi.",
    "This field is required.": "Bu maydon to‘ldirilishi shart.",
    "This field may not be blank.": "Bu maydon bo‘sh bo‘lishi mumkin emas.",
    "This field may not be null.": "Bu maydon bo‘sh bo‘lishi mumkin emas.",
    "A valid integer is required.": "Butun son kiritilishi kerak.",
    "A valid number is required.": "To‘g‘ri son kiritilishi kerak.",
    "Enter a valid email address.": "To‘g‘ri email manzil kiriting.",
    "Invalid data. Expected a dictionary, but got {datatype}.": "Ma’lumot formati noto‘g‘ri.",
}


def _translate(value):
    if isinstance(value, str):
        return UZ_MESSAGES.get(value, value)
    if isinstance(value, list):
        return [_translate(item) for item in value]
    if isinstance(value, dict):
        return {key: _translate(item) for key, item in value.items()}
    return value


def _flatten(detail):
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list) and detail:
        first = detail[0]
        if isinstance(first, str):
            return first
        return _flatten(first)
    if isinstance(detail, dict):
        if "detail" in detail:
            return _flatten(detail["detail"])
        for value in detail.values():
            return _flatten(value)
    return "So‘rovni bajarish imkonsiz. Ma’lumotlarni tekshirib qayta urinib ko‘ring."


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    detail = _translate(response.data)
    response.data = {
        "detail": _flatten(detail) if not isinstance(detail, str) else detail,
        "errors": detail if not isinstance(detail, str) else {"detail": detail},
    }

    if isinstance(exc, Throttled):
        wait = int(getattr(exc, "wait", 0) or 0)
        response.data["detail"] = (
            f"Juda ko‘p so‘rov yuborildi. Iltimos, {wait} soniyadan so‘ng qayta urinib ko‘ring."
        )

    if isinstance(exc, ValidationError) and not response.data.get("detail"):
        response.data["detail"] = "Kiritilgan ma’lumotlarda xatolik bor."
    return response
