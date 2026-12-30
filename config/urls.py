from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from django.views.generic import RedirectView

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
    path("", include("orders.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "orders.views.error_404"
handler500 = "orders.views.error_500"
