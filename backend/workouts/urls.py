from django.urls import path

from .views import (
    ActivityView,
    ExerciseListView,
    FinishSessionView,
    WorkoutPlanView,
    WorkoutSessionView,
)

urlpatterns = [
    path("exercises/", ExerciseListView.as_view(), name="exercise-list"),
    path("plan/", WorkoutPlanView.as_view(), name="workout-plan"),
    path("sessions/", WorkoutSessionView.as_view(), name="workout-sessions"),
    path("sessions/<int:session_id>/finish/", FinishSessionView.as_view(), name="finish-session"),
    path("activity/", ActivityView.as_view(), name="activity"),
]
