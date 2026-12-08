from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Profile
from common.permissions import IsNotBlocked

from .services import calculate_targets, daily_plan, meal_distribution


class TargetsView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        targets = calculate_targets(profile)
        return Response(
            {
                "targets": targets,
                "meal_plan": meal_distribution(targets["calories"]),
            }
        )


class RecommendationsView(APIView):
    permission_classes = [IsNotBlocked]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        targets = calculate_targets(profile)
        plan = daily_plan(profile, targets)
        return Response({"targets": targets, "plan": plan})
