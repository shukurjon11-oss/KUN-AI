from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Profile
from common.permissions import IsNotBlocked

from .models import Exercise, WorkoutSession
from .serializers import (
    ActivitySerializer,
    ExerciseSerializer,
    StartSessionSerializer,
    WorkoutSessionSerializer,
)
from .services import build_programs


class ExerciseListView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        queryset = Exercise.objects.filter(is_active=True)
        category = request.query_params.get("category")
        level = request.query_params.get("level")
        audience = request.query_params.get("audience")
        query = (request.query_params.get("q") or "").strip()
        if category:
            queryset = queryset.filter(category=category)
        if level:
            queryset = queryset.filter(level=level)
        if audience in ("male", "female"):
            queryset = queryset.filter(audience__in=["all", audience])
        if query:
            queryset = queryset.filter(name_uz__icontains=query)
        return Response({"exercises": ExerciseSerializer(queryset, many=True).data})


class WorkoutPlanView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        audience = request.query_params.get("audience", "all")
        return Response(build_programs(profile, audience))


class WorkoutSessionView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        sessions = WorkoutSession.objects.filter(user=request.user)[:20]
        return Response({"sessions": WorkoutSessionSerializer(sessions, many=True).data})

    def post(self, request):
        serializer = StartSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        session = WorkoutSession.objects.create(
            user=request.user,
            name=data["name"],
            program_key=data.get("program_key", ""),
            exercises=data.get("exercises", []),
        )
        return Response(
            {"session": WorkoutSessionSerializer(session).data}, status=status.HTTP_201_CREATED
        )


class FinishSessionView(APIView):
    permission_classes = [IsNotBlocked]

    def post(self, request, session_id):
        session = WorkoutSession.objects.filter(id=session_id, user=request.user).first()
        if not session:
            return Response({"detail": "Mashg‘ulot topilmadi."}, status=404)
        if session.completed:
            return Response({"session": WorkoutSessionSerializer(session).data})

        now = timezone.now()
        minutes = max(1, round((now - session.started_at).total_seconds() / 60))
        session.finished_at = now
        session.duration_minutes = minutes
        session.completed = True
        session.save(update_fields=["finished_at", "duration_minutes", "completed"])

        from .models import ActivityLog

        activity, _ = ActivityLog.objects.get_or_create(
            user=request.user, date=timezone.localdate()
        )
        activity.workout_minutes += minutes
        activity.save(update_fields=["workout_minutes", "updated_at"])

        return Response(
            {
                "session": WorkoutSessionSerializer(session).data,
                "activity": ActivitySerializer(activity).data,
            }
        )


class ActivityView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        from .models import ActivityLog

        activity, _ = ActivityLog.objects.get_or_create(
            user=request.user, date=timezone.localdate()
        )
        return Response(ActivitySerializer(activity).data)

    def post(self, request):
        from .models import ActivityLog

        activity, _ = ActivityLog.objects.get_or_create(
            user=request.user, date=timezone.localdate()
        )
        serializer = ActivitySerializer(activity, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
