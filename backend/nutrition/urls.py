from django.urls import path

from .views import RecommendationsView, TargetsView

urlpatterns = [
    path("targets/", TargetsView.as_view(), name="targets"),
    path("recommendations/", RecommendationsView.as_view(), name="recommendations"),
]
