"""Payment provider layer.

Each provider implements `create_payment`. Providers are selected by
PAYMENT_PROVIDER in settings so local gateways can be added without touching
the subscription logic.
"""
from django.conf import settings
from rest_framework.exceptions import APIException


class ProviderNotConfigured(APIException):
    status_code = 503
    default_detail = "To‘lov tizimi hali sozlanmagan."


class BasePaymentProvider:
    code = "base"
    label = "To‘lov tizimi"

    def create_payment(self, payment):
        raise NotImplementedError

    def payload(self, payment) -> dict:
        return {
            "payment_id": payment.pk,
            "amount_uzs": payment.amount_uzs,
            "provider": self.code,
            "instruction": "To‘lovni tasdiqlang.",
        }


class ManualProvider(BasePaymentProvider):
    """Local/dev provider: marks the payment as paid immediately when allowed."""

    code = "manual"
    label = "Sinov to‘lovi"

    def create_payment(self, payment):
        return self.payload(payment)


class ClickProvider(BasePaymentProvider):
    code = "click"
    label = "Click"

    def create_payment(self, payment):
        if not settings.CLICK_SECRET_KEY:
            raise ProviderNotConfigured(
                detail=(
                    "Click to‘lovi uchun CLICK_MERCHANT_ID, CLICK_SERVICE_ID va "
                    "CLICK_SECRET_KEY .env faylida sozlanishi kerak."
                )
            )
        return {
            **self.payload(payment),
            "instruction": "Click ilovasida to‘lovni yakunlang.",
            "checkout_url": (
                "https://my.click.uz/services/pay"
                f"?service_id={settings.CLICK_SERVICE_ID}"
                f"&merchant_id={settings.CLICK_MERCHANT_ID}"
                f"&amount={payment.amount_uzs}"
                f"&transaction_param={payment.pk}"
            ),
        }


class PaymeProvider(BasePaymentProvider):
    code = "payme"
    label = "Payme"

    def create_payment(self, payment):
        if not settings.PAYME_MERCHANT_ID:
            raise ProviderNotConfigured(
                detail=(
                    "Payme to‘lovi uchun PAYME_MERCHANT_ID va PAYME_SECRET_KEY "
                    ".env faylida sozlanishi kerak."
                )
            )
        return {
            **self.payload(payment),
            "instruction": "Payme ilovasida to‘lovni yakunlang.",
            "checkout_url": (
                f"https://checkout.paycom.uz/base64"
                f"?merchant={settings.PAYME_MERCHANT_ID}&amount={payment.amount_uzs * 100}"
                f"&account[payment_id]={payment.pk}"
            ),
        }


PROVIDERS = {
    "manual": ManualProvider,
    "click": ClickProvider,
    "payme": PaymeProvider,
}


def get_provider(code: str | None = None) -> BasePaymentProvider:
    code = code or settings.PAYMENT_PROVIDER or "manual"
    provider_class = PROVIDERS.get(code)
    if not provider_class:
        raise ProviderNotConfigured(
            detail=f"'{code}' to‘lov tizimi qo‘llab-quvvatlanmaydi. manual, click yoki payme tanlang."
        )
    return provider_class()
