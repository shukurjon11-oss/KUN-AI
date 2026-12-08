from django.utils import timezone
from rest_framework import serializers

from .models import MEAL_TYPES, FoodItem, MealAnalysisLog, MealEntry


class FoodItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodItem
        fields = [
            "id",
            "name_uz",
            "category",
            "calories_per_100g",
            "protein_per_100g",
            "fat_per_100g",
            "carbs_per_100g",
            "default_serving_g",
        ]


class MealEntrySerializer(serializers.ModelSerializer):
    meal_type_label = serializers.ReadOnlyField()
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = MealEntry
        fields = [
            "id",
            "name",
            "meal_type",
            "meal_type_label",
            "portion_grams",
            "calories",
            "protein_g",
            "fat_g",
            "carbs_g",
            "image_url",
            "source",
            "ai_confidence",
            "ai_advice",
            "consumed_at",
            "date",
        ]

    def get_image_url(self, obj):
        if not obj.image:
            return None
        request = self.context.get("request")
        url = obj.image.url
        return request.build_absolute_uri(url) if request else url


class MealEntryWriteSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    meal_type = serializers.ChoiceField(choices=MEAL_TYPES, default="lunch")
    food_id = serializers.IntegerField(required=False)
    portion_grams = serializers.IntegerField(min_value=1, max_value=3000, default=100)
    calories = serializers.IntegerField(min_value=0, max_value=5000, required=False)
    protein_g = serializers.DecimalField(max_digits=6, decimal_places=1, required=False)
    fat_g = serializers.DecimalField(max_digits=6, decimal_places=1, required=False)
    carbs_g = serializers.DecimalField(max_digits=6, decimal_places=1, required=False)
    consumed_at = serializers.DateTimeField(required=False)

    def validate(self, attrs):
        food_id = attrs.get("food_id")
        if food_id:
            food = FoodItem.objects.filter(id=food_id).first()
            if not food:
                raise serializers.ValidationError({"food_id": "Bunday oziq-ovqat topilmadi."})
            nutrition = food.nutrition_for(attrs["portion_grams"])
            attrs["name"] = attrs.get("name") or food.name_uz
            attrs.setdefault("calories", nutrition["calories"])
            attrs.setdefault("protein_g", nutrition["protein_g"])
            attrs.setdefault("fat_g", nutrition["fat_g"])
            attrs.setdefault("carbs_g", nutrition["carbs_g"])
        else:
            if attrs.get("calories") is None:
                raise serializers.ValidationError(
                    {"calories": "Kaloriya kiriting yoki bazadan taom tanlang."}
                )
            if not (attrs.get("name") or "").strip():
                raise serializers.ValidationError({"name": "Taom nomini kiriting."})

        consumed_at = attrs.get("consumed_at")
        if consumed_at and consumed_at > timezone.now():
            raise serializers.ValidationError(
                {"consumed_at": "Kelajak vaqti uchun ovqat qo‘shib bo‘lmaydi."}
            )
        return attrs


class SaveAnalysisSerializer(serializers.Serializer):
    analysis_id = serializers.IntegerField()
    meal_type = serializers.ChoiceField(choices=MEAL_TYPES)
    name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    portion_grams = serializers.IntegerField(min_value=1, max_value=3000, required=False)
    calories = serializers.IntegerField(min_value=0, max_value=5000, required=False)
    protein_g = serializers.DecimalField(max_digits=6, decimal_places=1, required=False)
    fat_g = serializers.DecimalField(max_digits=6, decimal_places=1, required=False)
    carbs_g = serializers.DecimalField(max_digits=6, decimal_places=1, required=False)
    consumed_at = serializers.DateTimeField(required=False)

    def validate_analysis_id(self, value):
        request = self.context["request"]
        log = MealAnalysisLog.objects.filter(
            id=value, user=request.user, success=True, status=MealAnalysisLog.STATUS_PREVIEW
        ).first()
        if not log:
            raise serializers.ValidationError(
                "Tahlil topilmadi yoki allaqachon saqlangan. Qaytadan tahlil qiling."
            )
        self.context["analysis"] = log
        return value
