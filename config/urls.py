import re
from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import Http404
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve as django_static_serve

from orders import views as order_views
from orders.sitemaps import DemoViewSitemap, ProjectSitemap, StaticViewSitemap

sitemaps = {
    "static": StaticViewSitemap,
    "demos": DemoViewSitemap,
    "projects": ProjectSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    # The old /shop/ demo was superseded by the LUXORA storefront and its
    # templates were never completed. Keep the legacy code on disk but send
    # visitors to the maintained demo instead of a server error.
    path(
        "shop/",
        RedirectView.as_view(url="/demos/luxora/", permanent=True),
        name="legacy_shop",
    ),
    path(
        "shop/<path:rest>/",
        RedirectView.as_view(url="/demos/luxora/", permanent=True),
    ),
    path("demos/luxora/", include("luxora.urls")),
    path("demos/bella/", include("bella.urls")),
    path("demos/grand-palace/", include("grandpalace.urls")),
    path("robots.txt", order_views.robots_txt, name="robots_txt"),
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
]


def serve_media(request, path):
    """Serve MEDIA_ROOT files in both DEBUG and production.

    WhiteNoise serves STATIC_ROOT only and never serves MEDIA_URL. Committed
    demo images live in MEDIA_ROOT from the git checkout and must remain
    reachable when DEBUG=False on Render. settings.MEDIA_ROOT is read per
    request (honouring DJANGO_MEDIA_ROOT and override_settings). If an external
    MEDIA_ROOT (e.g. a persistent disk) is used and does not contain the file,
    fall back to the committed repository media/ directory for demo assets.
    Directory listing is disabled and safe_join blocks path traversal.
    """
    media_root = Path(settings.MEDIA_ROOT).resolve()
    try:
        return django_static_serve(
            request,
            path,
            document_root=str(media_root),
            show_indexes=False,
        )
    except Http404:
        repo_media = (Path(settings.BASE_DIR) / "media").resolve()
        if media_root == repo_media:
            raise
        return django_static_serve(
            request,
            path,
            document_root=str(repo_media),
            show_indexes=False,
        )


urlpatterns += [
    re_path(
        rf"^{re.escape(settings.MEDIA_URL.lstrip('/'))}(?P<path>.*)$",
        serve_media,
        name="media_file",
    ),
    path("", include("orders.urls")),
]

handler404 = "orders.views.error_404"
handler500 = "orders.views.error_500"
