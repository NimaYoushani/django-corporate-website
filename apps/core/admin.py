from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse

from .models import Advantage, PageSEO, SiteSettings, VisionItem

admin.site.site_header = "مدیریت وب‌سایت سازگار صنعت کاسپین"
admin.site.site_title = "مدیریت سایت SSC"
admin.site.index_title = "مدیریت محتوای وب‌سایت"


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """تنظیمات سایت فقط یک رکورد دارند؛ فهرست مستقیم به فرم ویرایش هدایت می‌شود."""

    fieldsets = (
        (
            "هویت شرکت",
            {
                "fields": (
                    "name_fa",
                    "name_en",
                    "short_name",
                    "founded_year",
                    "headquarters",
                    "activity_area",
                    "activity_field",
                    "registration_number",
                    "show_registration_number",
                    "logo",
                )
            },
        ),
        (
            "اطلاعات تماس و نقشه",
            {
                "fields": (
                    "address",
                    "postal_code",
                    "phone",
                    "mobile",
                    "email",
                    "domain",
                    "map_embed_url",
                    "contact_form_enabled",
                    "contact_notify_email",
                )
            },
        ),
        (
            "بنر صفحهٔ اصلی",
            {
                "fields": (
                    "hero_eyebrow",
                    "hero_title",
                    "hero_lead",
                    "hero_image",
                    "hero_image_alt",
                    "cta_title",
                    "cta_text",
                    "cta_banner_image",
                )
            },
        ),
        ("صفحهٔ اصلی — معرفی کوتاه", {"fields": ("home_about_title", "home_about_text", "home_highlights")}),
        (
            "صفحهٔ درباره ما",
            {"fields": ("about_text", "history_text", "mission_text", "vision_intro", "vision_note")},
        ),
        ("صفحهٔ خدمات", {"fields": ("services_banner_image",)}),
        ("فوتر و سئوی پیش‌فرض", {"fields": ("footer_text", "default_meta_description", "default_og_image")}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        site = SiteSettings.load()
        return HttpResponseRedirect(reverse("admin:core_sitesettings_change", args=[site.pk]))


@admin.register(PageSEO)
class PageSEOAdmin(admin.ModelAdmin):
    list_display = ("page", "meta_title", "meta_description")
    fields = ("page", "meta_title", "meta_description", "og_image")


@admin.register(Advantage)
class AdvantageAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order", "is_active")
    list_display_links = ("title",)
    list_editable = ("order", "is_active")
    fields = ("title", "text", "icon", "order", "is_active")


@admin.register(VisionItem)
class VisionItemAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order", "is_active")
    list_display_links = ("title",)
    list_editable = ("order", "is_active")
    fields = ("title", "icon", "order", "is_active")
