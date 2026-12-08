from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve as static_serve

from common.views import HealthView, spa_index

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", HealthView.as_view(), name="health"),
    path("api/accounts/", include("accounts.urls")),
    path("api/nutrition/", include("nutrition.urls")),
    path("api/meals/", include("meals.urls")),
    path("api/workouts/", include("workouts.urls")),
    path("api/hydration/", include("hydration.urls")),
    path("api/sleep/", include("sleep.urls")),
    path("api/reports/", include("reports.urls")),
    path("api/subscriptions/", include("subscriptions.urls")),
    path("api/notifications/", include("notifications.urls")),
    path("api/ai/", include("ai_assistant.urls")),
    # Yuklangan rasmlar (ovqat tahlili) — Railway volume'da saqlanadi
    re_path(r"^media/(?P<path>.*)$", static_serve, {"document_root": settings.MEDIA_ROOT}),
    # Mini App: qolgan barcha yo‘llar React ilovasiga (SPA fallback)
    re_path(r"^(?!api/|admin/|static/|media/|assets/).*$", spa_index, name="spa"),
]

admin.site.site_header = "Kun AI boshqaruv paneli"
admin.site.site_title = "Kun AI"
admin.site.index_title = "Boshqaruv"
