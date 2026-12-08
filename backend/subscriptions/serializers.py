from rest_framework import serializers

from .models import Payment, Plan, Subscription


class PlanSerializer(serializers.ModelSerializer):
    yearly_price_uzs = serializers.SerializerMethodField()

    class Meta:
        model = Plan
        fields = [
            "code",
            "name",
            "tagline",
            "price_uzs",
            "yearly_price_uzs",
            "daily_analysis_limit",
            "has_ai_chat",
            "chat_daily_limit",
            "has_detailed_reports",
            "has_advanced_stats",
            "features",
        ]

    def get_yearly_price_uzs(self, obj):
        # Yillik to‘lov: 12 oy narxidan 2 oy chegirma bilan
        return round(obj.price_uzs * 12 * 0.83, -2) if obj.price_uzs else 0


class PaymentSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source="plan.name", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "plan",
            "plan_name",
            "amount_uzs",
            "provider",
            "period",
            "status",
            "created_at",
            "paid_at",
        ]
        read_only_fields = fields


class SubscriptionSerializer(serializers.ModelSerializer):
    plan = PlanSerializer(read_only=True)

    class Meta:
        model = Subscription
        fields = ["id", "plan", "period", "started_at", "expires_at", "is_active"]
