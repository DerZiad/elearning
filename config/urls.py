from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    path("Auth/", include("apps.accounts.urls", namespace="Authentification")),
    path("Horen/", include("apps.horen.urls", namespace="Horen")),
    path("Lesen/", include("apps.lesen.urls", namespace="Lesen")),
    path("Schreiben/", include("apps.schreiben.urls", namespace="Schreiben")),
    path("Grammar/", include("apps.grammar.urls", namespace="Grammar")),
    path("", include("apps.home.urls", namespace="Home")),
    # Uploaded pictures, audio tracks and PDFs. Served by Django so the
    # project runs with a single container; put a CDN/nginx in front for prod.
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
