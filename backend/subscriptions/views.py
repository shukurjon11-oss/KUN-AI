from django.conf import settings
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import IsNotBlocked

from .models import Payment, Plan
from .providers import get_provider
from .serializers import PaymentSerializer, PlanSerializer
from .services import (
    activate_subscription,
    ensure_plans,
    get_active_subscription,
    get_plan_by_code,
    plan_snapshot,
)


class PlanListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        ensure_plans()
        plans = Plan.objects.filter(is_active=True).order_by("sort_order", "price_uzs")
        return Response({"plans": PlanSerializer(plans, many=True).data})


class MySubscriptionView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        subscription = get_active_subscription(request.user)
        return Response(
            {
                **plan_snapshot(request.user),
                "subscription": (
                    {
                        "id": subscription.id,
                        "period": subscription.period,
                        "started_at": subscription.started_at,
                        "expires_at": subscription.expires_at,
                        "plan": subscription.plan.name,
                    }
                    if subscription
                    else None
                ),
                "payments": PaymentSerializer(
                    Payment.objects.filter(user=request.user).order_by("-created_at")[:10],
                    many=True,
                ).data,
            }
        )


class CheckoutView(APIView):
    """Creates a pending payment and returns provider instructions."""

    permission_classes = [IsNotBlocked]

    def post(self, request):
        plan_code = (request.data.get("plan_code") or "").strip()
        period = request.data.get("period") or "month"
        if period not in ("month", "year"):
            return Response({"detail": "Davr faqat month yoki year bo‘lishi mumkin."}, status=400)
        if plan_code not in ("pro", "pro_plus"):
            return Response({"detail": "Tanlangan tarif mavjud emas."}, status=400)

        plan = get_plan_by_code(plan_code)
        months = 12 if period == "year" else 1
        amount = plan.price_uzs * months
        if period == "year":
            amount = round(amount * 0.83, -2)  # 2 oy sovg‘a

        provider = get_provider()
        payment = Payment.objects.create(
            user=request.user,
            plan=plan,
            amount_uzs=int(amount),
            provider=provider.code,
            period=period,
            status=Payment.STATUS_PENDING,
        )
        payload = provider.create_payment(payment)

        if provider.code == "manual" and settings.ALLOW_TEST_PAYMENTS:
            payment.status = Payment.STATUS_PAID
            payment.paid_at = timezone.now()
            payment.external_id = f"manual-{payment.pk}"
            payment.save(update_fields=["status", "paid_at", "external_id"])
            activate_subscription(request.user, plan, period=period, payment=payment)
            payload["status"] = "paid"
            payload["instruction"] = "Sinov to‘lovi tasdiqlandi. Obuna faollashtirildi."
            payload["subscription"] = plan_snapshot(request.user)

        return Response(
            {
                "payment": PaymentSerializer(payment).data,
                "provider": payload,
                "test_mode": settings.ALLOW_TEST_PAYMENTS,
            },
            status=status.HTTP_201_CREATED,
        )


class CancelPaymentView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request, payment_id):
        payment = Payment.objects.filter(id=payment_id, user=request.user).first()
        if not payment:
            return Response({"detail": "To‘lov topilmadi."}, status=404)
        if payment.status == Payment.STATUS_PENDING:
            payment.status = Payment.STATUS_CANCELED
            payment.save(update_fields=["status"])
        return Response(PaymentSerializer(payment).data)
