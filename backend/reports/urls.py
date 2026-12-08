from django.urls import path

from .views import (
    DailyReportView,
    DashboardView,
    MonthlyReportView,
    WeeklyReportView,
    WeightHistoryView,
)

urlpatterns = [
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("daily/", DailyReportView.as_view(), name="daily-report"),
    path("weekly/", WeeklyReportView.as_view(), name="weekly-report"),
    path("monthly/", MonthlyReportView.as_view(), name="monthly-report"),
    path("weight/", WeightHistoryView.as_view(), name="weight-history"),
]
