from django.urls import path

from .views import ChatHistoryView, ChatStatusView, ChatView

urlpatterns = [
    path("chat/", ChatView.as_view(), name="ai-chat"),
    path("history/", ChatHistoryView.as_view(), name="ai-history"),
    path("status/", ChatStatusView.as_view(), name="ai-status"),
]
