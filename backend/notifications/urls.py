from django.urls import path

from .views import (
    InboxView,
    MarkInboxReadView,
    ReminderOverviewView,
    ReminderSettingsView,
    RunRemindersView,
    SnoozeView,
    TestNotificationView,
)

urlpatterns = [
    path("settings/", ReminderSettingsView.as_view(), name="reminder-settings"),
    path("overview/", ReminderOverviewView.as_view(), name="reminder-overview"),
    path("test/", TestNotificationView.as_view(), name="test-notification"),
    path("snooze/", SnoozeView.as_view(), name="reminder-snooze"),
    path("inbox/", InboxView.as_view(), name="notification-inbox"),
    path("inbox/read/", MarkInboxReadView.as_view(), name="notification-inbox-read"),
    path("run/", RunRemindersView.as_view(), name="run-reminders"),
]
