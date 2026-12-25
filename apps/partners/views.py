from django.shortcuts import render

from apps.core.helpers import get_site_settings
from apps.core.seo import build_seo

from .models import Partner


def partner_list(request):
    site = get_site_settings(request)
    context = {
        "seo": build_seo(request, "partners", site),
        "partners": Partner.objects.filter(is_active=True),
    }
    return render(request, "partners/list.html", context)
