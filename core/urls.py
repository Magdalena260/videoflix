from pathlib import Path

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("auth_app.urls")),
    path("api/", include("content.urls")),
]

if settings.DEBUG:
    urlpatterns += static(
        f"{settings.MEDIA_URL.rstrip('/')}/thumbnails/",
        document_root=Path(settings.MEDIA_ROOT) / "thumbnails",
    )
