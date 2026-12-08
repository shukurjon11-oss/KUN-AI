from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AnalyzeMealView,
    FoodSearchView,
    MealViewSet,
    SaveAnalysisView,
    TodayMealsView,
    UsageView,
)

router = DefaultRouter()
router.register("entries", MealViewSet, basename="meal")

urlpatterns = [
    path("analyze/", AnalyzeMealView.as_view(), name="meal-analyze"),
    path("save-analysis/", SaveAnalysisView.as_view(), name="meal-save-analysis"),
    path("today/", TodayMealsView.as_view(), name="meals-today"),
    path("foods/", FoodSearchView.as_view(), name="food-search"),
    path("usage/", UsageView.as_view(), name="meal-usage"),
    path("", include(router.urls)),
]
