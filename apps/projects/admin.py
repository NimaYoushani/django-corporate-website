from django.contrib import admin

from apps.core.admin_utils import jalali_column

from .models import Project, ProjectCategory, ProjectImage


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 3
    fields = ("image", "alt_text", "order")


@admin.register(ProjectCategory)
class ProjectCategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "order")
    list_display_links = ("title",)
    list_editable = ("order",)
    fields = ("title", "slug", "order")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "partner", "order", "is_active", "show_on_home", "updated_jalali")
    list_display_links = ("title",)
    list_editable = ("order", "is_active", "show_on_home")
    list_filter = ("is_active", "category", "show_on_home")
    search_fields = ("title", "summary", "description")
    inlines = [ProjectImageInline]
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "partner", "is_active", "show_on_home", "order")}),
        ("متن‌ها", {"fields": ("summary", "description", "location", "period")}),
        ("تصاویر", {"fields": ("cover_image", "logo")}),
        ("سئو", {"classes": ("collapse",), "fields": ("meta_title", "meta_description")}),
    )

    updated_jalali = jalali_column("updated_at", "آخرین ویرایش")
