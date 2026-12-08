from django.urls import path

from .views import WaterAddView, WaterDeleteView, WaterTodayView

urlpatterns = [
    path("today/", WaterTodayView.as_view(), name="water-today"),
    path("logs/", WaterAddView.as_view(), name="water-add"),
    path("logs/<int:log_id>/", WaterDeleteView.as_view(), name="water-delete"),
]
