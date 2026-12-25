from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render

from apps.partners.models import Partner
from apps.projects.models import Project
from apps.services.models import Service, ServiceChip

from .helpers import get_site_settings
from .models import Advantage, VisionItem
from .seo import build_seo, organization_json_ld
from .utils.persian import split_lines


def home(request):
    site = get_site_settings(request)
    context = {
        "seo": build_seo(request, "home", site),
        "json_ld": organization_json_ld(site),
        "services": list(Service.objects.filter(is_active=True)),
        "container_types": ServiceChip.objects.filter(show_on_home=True, service__is_active=True)
        .select_related("service")
        .order_by("service__order", "service__id", "order", "id"),
        "advantages": Advantage.objects.filter(is_active=True),
        "home_projects": Project.objects.filter(is_active=True, show_on_home=True)
        .select_related("category", "partner")
        .prefetch_related("images")[:6],
        "home_partners": Partner.objects.filter(is_active=True, show_on_home=True),
        "highlights": split_lines(site.home_highlights),
    }
    return render(request, "home.html", context)


def about(request):
    site = get_site_settings(request)
    context = {
        "seo": build_seo(request, "about", site),
        "advantages": Advantage.objects.filter(is_active=True),
        "vision_items": VisionItem.objects.filter(is_active=True),
    }
    return render(request, "about.html", context)


def robots_txt(request):
    if settings.BLOCK_ROBOTS:
        lines = ["User-agent: *", "Disallow: /"]
    else:
        lines = [
            "User-agent: *",
            "Disallow: /%s" % settings.ADMIN_URL,
            "",
            "Sitemap: %s/sitemap.xml" % settings.SITE_URL,
        ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")
