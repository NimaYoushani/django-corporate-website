from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render

from apps.core.helpers import get_site_settings
from apps.core.seo import build_seo

from .models import Service, ServiceFeature


def service_list(request):
    site = get_site_settings(request)
    context = {
        "seo": build_seo(request, "services", site),
        "services": Service.objects.filter(is_active=True).prefetch_related("chips"),
        "features": ServiceFeature.objects.filter(is_active=True),
    }
    return render(request, "services/list.html", context)


def service_detail(request, slug):
    service = get_object_or_404(Service.objects.prefetch_related("chips"), slug=slug, is_active=True)
    if not service.has_detail:
        # خدماتی که شرح کامل ندارند صفحهٔ مستقل ندارند؛ به بخش خودشان در صفحهٔ خدمات می‌رویم.
        return HttpResponseRedirect(service.get_absolute_url())
    site = get_site_settings(request)
    seo = build_seo(
        request,
        "services",
        site,
        obj=service,
        title=service.title,
        description=service.summary or service.description,
        image_url=service.page_image_url,
    )
    other_services = Service.objects.filter(is_active=True).exclude(pk=service.pk)
    return render(
        request,
        "services/detail.html",
        {"seo": seo, "service": service, "other_services": other_services},
    )
