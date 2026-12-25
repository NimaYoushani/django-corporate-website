import logging

from django.conf import settings
from django.urls import reverse

from .helpers import get_site_settings
from .utils.jalali import jalali_year_now

logger = logging.getLogger(__name__)

NAV_ITEMS = (
    ("home", "خانه", "core:home"),
    ("about", "درباره ما", "core:about"),
    ("services", "خدمات", "services:list"),
    ("projects", "پروژه‌ها", "projects:list"),
    ("partners", "مشتریان و همکاران", "partners:list"),
    ("certificates", "گواهینامه‌ها", "certificates:list"),
)


def site(request):
    """متغیرهای مشترک همهٔ قالب‌ها: تنظیمات سایت، منوها و سال شمسی فوتر."""
    site_settings = get_site_settings(request)

    path = request.path.strip("/")
    active = path.split("/")[0] if path else "home"

    nav_items = [
        {"key": key, "label": label, "url": reverse(url_name), "active": key == active}
        for key, label, url_name in NAV_ITEMS
    ]
    contact_url = reverse("contact:contact")
    footer_pages = nav_items + [
        {"key": "contact", "label": "تماس با ما", "url": contact_url, "active": active == "contact"}
    ]

    try:
        from apps.services.models import Service

        footer_services = list(Service.objects.filter(is_active=True))
    except Exception:
        logger.exception("Could not load footer services")
        footer_services = []

    return {
        "site": site_settings,
        "site_url": settings.SITE_URL,
        "block_robots": settings.BLOCK_ROBOTS,
        "nav_items": nav_items,
        "nav_active": active,
        "footer_pages": footer_pages,
        "footer_services": footer_services,
        "contact_url": contact_url,
        "jalali_year": jalali_year_now(),
    }
