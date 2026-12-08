from django.urls import path

from .views import SleepDetailView, SleepListCreateView, SleepRecommendationView

urlpatterns = [
    path("logs/", SleepListCreateView.as_view(), name="sleep-logs"),
    path("logs/<int:log_id>/", SleepDetailView.as_view(), name="sleep-delete"),
    path("recommendation/", SleepRecommendationView.as_view(), name="sleep-recommendation"),
]
