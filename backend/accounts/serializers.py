from django.utils import timezone
from rest_framework import serializers

from nutrition.services import calculate_targets

from .models import Profile, User, WeightEntry


class ProfileSerializer(serializers.ModelSerializer):
    bmi = serializers.ReadOnlyField()
    activity_label = serializers.CharField(source="get_activity_level_display", read_only=True)
    goal_label = serializers.CharField(source="get_goal_display", read_only=True)
    gender_label = serializers.CharField(source="get_gender_display", read_only=True)

    class Meta:
        model = Profile
        fields = [
            "age",
            "gender",
            "gender_label",
            "height_cm",
            "current_weight_kg",
            "target_weight_kg",
            "activity_level",
            "activity_label",
            "goal",
            "goal_label",
            "health_notes",
            "has_medical_condition",
            "is_pregnant",
            "has_injury",
            "onboarding_completed",
            "bmi",
        ]
        read_only_fields = ["onboarding_completed", "bmi"]

    def validate_age(self, value):
        if value is not None and not 12 <= value <= 100:
            raise serializers.ValidationError("Yosh 12 va 100 oralig‘ida bo‘lishi kerak.")
        return value

    def validate_height_cm(self, value):
        if value is not None and not 100 <= float(value) <= 250:
            raise serializers.ValidationError("Bo‘y 100 va 250 sm oralig‘ida bo‘lishi kerak.")
        return value

    def validate_current_weight_kg(self, value):
        if value is not None and not 30 <= float(value) <= 300:
            raise serializers.ValidationError("Vazn 30 va 300 kg oralig‘ida bo‘lishi kerak.")
        return value

    def validate_target_weight_kg(self, value):
        if value is not None and not 30 <= float(value) <= 300:
            raise serializers.ValidationError("Maqsad vazn 30 va 300 kg oralig‘ida bo‘lishi kerak.")
        return value

    def validate(self, attrs):
        profile = self.instance
        if profile and attrs.get("is_pregnant") and (attrs.get("gender") or profile.gender) == "male":
            raise serializers.ValidationError(
                {"is_pregnant": "Homiladorlik faqat ayol jinsi uchun belgilanadi."}
            )
        return attrs


class MeSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()
    subscription = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "telegram_id",
            "username",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "is_blocked",
            "profile",
            "subscription",
        ]

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()

    def get_subscription(self, obj):
        from subscriptions.services import get_plan_for_user

        plan = get_plan_for_user(obj)
        return {
            "plan_code": plan.code,
            "plan_name": plan.name,
            "daily_analysis_limit": plan.daily_analysis_limit,
            "has_ai_chat": plan.has_ai_chat,
        }


class MeUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone"]

    def validate_first_name(self, value):
        value = (value or "").strip()
        if len(value) < 2:
            raise serializers.ValidationError("Ism kamida 2 ta harfdan iborat bo‘lishi kerak.")
        return value

    def validate_phone(self, value):
        value = (value or "").strip()
        if value and len(value) < 7:
            raise serializers.ValidationError("Telefon raqamini to‘liq kiriting.")
        return value


class OnboardingSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    age = serializers.IntegerField(min_value=12, max_value=100)
    gender = serializers.ChoiceField(choices=Profile.GENDER_CHOICES)
    height_cm = serializers.DecimalField(max_digits=5, decimal_places=1, min_value=100, max_value=250)
    current_weight_kg = serializers.DecimalField(
        max_digits=5, decimal_places=1, min_value=30, max_value=300
    )
    target_weight_kg = serializers.DecimalField(
        max_digits=5, decimal_places=1, min_value=30, max_value=300
    )
    activity_level = serializers.ChoiceField(choices=Profile.ACTIVITY_CHOICES)
    goal = serializers.ChoiceField(choices=Profile.GOAL_CHOICES)
    health_notes = serializers.CharField(required=False, allow_blank=True, max_length=1000)
    has_medical_condition = serializers.BooleanField(required=False, default=False)
    is_pregnant = serializers.BooleanField(required=False, default=False)
    has_injury = serializers.BooleanField(required=False, default=False)

    def validate_first_name(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Ism kamida 2 ta harfdan iborat bo‘lishi kerak.")
        return value

    def validate(self, attrs):
        if attrs.get("is_pregnant") and attrs.get("gender") != Profile.GENDER_FEMALE:
            raise serializers.ValidationError(
                {"is_pregnant": "Homiladorlik faqat ayol jinsi uchun belgilanadi."}
            )
        if attrs["goal"] == "lose" and attrs["target_weight_kg"] >= attrs["current_weight_kg"]:
            raise serializers.ValidationError(
                {"target_weight_kg": "Ozish uchun maqsad vazn hozirgi vazndan kam bo‘lishi kerak."}
            )
        if attrs["goal"] == "gain" and attrs["target_weight_kg"] <= attrs["current_weight_kg"]:
            raise serializers.ValidationError(
                {"target_weight_kg": "Vazn olish uchun maqsad vazn hozirgi vazndan ko‘p bo‘lishi kerak."}
            )
        return attrs


class WeightEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = WeightEntry
        fields = ["id", "weight_kg", "measured_at", "created_at"]
        read_only_fields = ["created_at"]

    def validate_weight_kg(self, value):
        if not 30 <= float(value) <= 300:
            raise serializers.ValidationError("Vazn 30 va 300 kg oralig‘ida bo‘lishi kerak.")
        return value

    def validate_measured_at(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Kelajak sanasi uchun vazn kiritib bo‘lmaydi.")
        return value

    def create(self, validated_data):
        user = self.context["request"].user
        entry, _ = WeightEntry.objects.update_or_create(
            user=user,
            measured_at=validated_data["measured_at"],
            defaults={"weight_kg": validated_data["weight_kg"]},
        )
        return entry


class TargetsPreviewSerializer(serializers.Serializer):
    """Read-only helper used by the profile endpoint."""

    def to_representation(self, instance):
        return calculate_targets(instance)
