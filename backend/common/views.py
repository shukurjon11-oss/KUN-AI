from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404
from django.utils import timezone
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"status": "ok", "service": "Kun AI", "time": timezone.now()})


def spa_index(request, *args, **kwargs):
    """Mini App (React) `index.html` faylini qaytaradi.

    `/`, `/reports`, `/reminders` kabi barcha yo‘llar shu yerga tushadi —
    yo‘naltirishni React Router bajaradi.
    """
    dist = Path(getattr(settings, "FRONTEND_DIST", settings.BASE_DIR / "static" / "app"))
    index = dist / "index.html"
    if not index.exists():
        raise Http404(
            "Frontend yig‘ilmagan: backend/static/app/index.html topilmadi. "
            "Docker image ichida frontend avtomatik yig‘iladi."
        )
    response = FileResponse(index.open("rb"), content_type="text/html; charset=utf-8")
    response["Cache-Control"] = "no-store"
    return response
