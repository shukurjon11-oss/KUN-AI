from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    DevLoginView,
    MeView,
    OnboardingView,
    ProfileView,
    TelegramAuthView,
    WeightEntryListCreateView,
)

urlpatterns = [
    path("auth/telegram/", TelegramAuthView.as_view(), name="telegram-auth"),
    path("auth/dev-login/", DevLoginView.as_view(), name="dev-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("onboarding/", OnboardingView.as_view(), name="onboarding"),
    path("weight/", WeightEntryListCreateView.as_view(), name="weight-list"),
]
