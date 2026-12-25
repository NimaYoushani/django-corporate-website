from urllib.parse import urlparse

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.projects.models import Project
from apps.services.models import Service


class BaseSitemap(Sitemap):
    """دامنه و پروتکل را از SITE_URL می‌گیرد تا نسخهٔ www/غیر www با هم قاطی نشوند."""

    protocol = urlparse(settings.SITE_URL).scheme or "https"

    def get_domain(self, site=None):
        return urlparse(settings.SITE_URL).netloc


class StaticViewSitemap(BaseSitemap):
    changefreq = "monthly"

    def items(self):
        return [
            "core:home",
            "core:about",
            "services:list",
            "projects:list",
            "partners:list",
            "certificates:list",
            "contact:contact",
        ]

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return 1.0 if item == "core:home" else 0.8


class ServiceSitemap(BaseSitemap):
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return [service for service in Service.objects.filter(is_active=True) if service.has_detail]

    def lastmod(self, obj):
        return obj.updated_at


class ProjectSitemap(BaseSitemap):
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        projects = Project.objects.filter(is_active=True).prefetch_related("images")
        return [project for project in projects if project.has_detail]

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {
    "pages": StaticViewSitemap,
    "services": ServiceSitemap,
    "projects": ProjectSitemap,
}
