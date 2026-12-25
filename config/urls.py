from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.static import serve

from apps.core import views as core_views
from apps.core.sitemaps import SITEMAPS

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", core_views.robots_txt, name="robots"),
    path("", include("apps.core.urls")),
    path("services/", include("apps.services.urls")),
    path("projects/", include("apps.projects.urls")),
    path("partners/", include("apps.partners.urls")),
    path("certificates/", include("apps.certificates.urls")),
    path("contact/", include("apps.contact.urls")),
]

if settings.SERVE_MEDIA:
    # سرو فایل‌های بارگذاری‌شده از پنل مدیریت. اگر Apache پوشهٔ media را مستقیم سرو کند، این مسیر استفاده نمی‌شود.
    urlpatterns += [
        re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    ]
