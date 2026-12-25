from django.http import Http404
from django.shortcuts import get_object_or_404, render

from apps.core.helpers import get_site_settings
from apps.core.seo import build_seo

from .models import Project, ProjectCategory


def project_list(request):
    site = get_site_settings(request)
    projects = (
        Project.objects.filter(is_active=True)
        .select_related("category", "partner")
        .prefetch_related("images")
    )
    categories = ProjectCategory.objects.filter(projects__is_active=True).distinct()
    context = {
        "seo": build_seo(request, "projects", site),
        "projects": projects,
        "categories": categories,
    }
    return render(request, "projects/list.html", context)


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.select_related("category", "partner").prefetch_related("images"),
        slug=slug,
        is_active=True,
    )
    if not project.has_detail:
        # پروژهٔ بدون شرح و گالری صفحهٔ مستقل ندارد.
        raise Http404("پروژه صفحهٔ جزئیات ندارد.")
    site = get_site_settings(request)
    seo = build_seo(
        request,
        "projects",
        site,
        obj=project,
        title=project.title,
        description=project.summary or project.description,
        image_url=project.card_image_url,
    )
    other_projects = (
        Project.objects.filter(is_active=True)
        .exclude(pk=project.pk)
        .select_related("category", "partner")
        .prefetch_related("images")[:3]
    )
    return render(
        request,
        "projects/detail.html",
        {"seo": seo, "project": project, "gallery": list(project.images.all()), "other_projects": other_projects},
    )
