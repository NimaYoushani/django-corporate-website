from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone

from apps.core.helpers import get_site_settings
from apps.core.seo import build_seo

from .models import Certificate


def certificate_list(request):
    site = get_site_settings(request)
    today = timezone.localdate()
    # مدارک غیرفعال یا منقضی‌شده هرگز نمایش داده نمی‌شوند.
    certificates = Certificate.objects.filter(is_active=True).filter(
        Q(valid_until__isnull=True) | Q(valid_until__gte=today)
    )
    context = {
        "seo": build_seo(request, "certificates", site),
        "certificates": certificates,
    }
    return render(request, "certificates/list.html", context)
