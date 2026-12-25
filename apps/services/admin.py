from django.contrib import admin

from apps.core.admin_utils import jalali_column

from .models import Service, ServiceChip, ServiceFeature


class ServiceChipInline(admin.TabularInline):
    model = ServiceChip
    extra = 1
    fields = ("text", "latin_text", "icon", "show_on_home", "order")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "order", "is_active", "updated_jalali")
    list_display_links = ("title",)
    list_editable = ("order", "is_active")
    search_fields = ("title", "summary", "description")
    inlines = [ServiceChipInline]
    fieldsets = (
        (None, {"fields": ("title", "slug", "is_active", "order")}),
        ("متن‌ها", {"fields": ("eyebrow", "chip_label", "icon", "summary", "description", "sub_label")}),
        ("تصاویر", {"fields": ("image", "image_alt", "banner_image")}),
        ("صفحهٔ جزئیات (اختیاری)", {"fields": ("details",)}),
        ("سئو", {"classes": ("collapse",), "fields": ("meta_title", "meta_description")}),
    )

    updated_jalali = jalali_column("updated_at", "آخرین ویرایش")


@admin.register(ServiceFeature)
class ServiceFeatureAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order", "is_active")
    list_display_links = ("title",)
    list_editable = ("order", "is_active")
    fields = ("title", "icon", "order", "is_active")
