from rest_framework import serializers

from .models import ActivityLog, Exercise, WorkoutSession


class ExerciseSerializer(serializers.ModelSerializer):
    category_label = serializers.CharField(source="get_category_display", read_only=True)
    level_label = serializers.CharField(source="get_level_display", read_only=True)

    class Meta:
        model = Exercise
        fields = [
            "id",
            "name_uz",
            "category",
            "category_label",
            "level",
            "level_label",
            "sets",
            "reps",
            "rest_seconds",
            "duration_min",
            "instructions",
            "image",
            "audience",
        ]


class WorkoutSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkoutSession
        fields = [
            "id",
            "name",
            "program_key",
            "exercises",
            "started_at",
            "finished_at",
            "duration_minutes",
            "completed",
        ]
        read_only_fields = ["started_at", "finished_at", "duration_minutes", "completed"]


class StartSessionSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, default="Mashg‘ulot")
    program_key = serializers.CharField(max_length=40, required=False, allow_blank=True)
    exercises = serializers.ListField(child=serializers.DictField(), required=False, default=list)


class ActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = ["date", "steps", "workout_minutes", "updated_at"]

    def validate_steps(self, value):
        if value < 0 or value > 100000:
            raise serializers.ValidationError("Qadamlar 0 va 100 000 oralig‘ida bo‘lishi kerak.")
        return value
