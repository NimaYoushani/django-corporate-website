from django.contrib import admin

from .models import Partner


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "has_logo", "order", "is_active", "show_on_home")
    list_display_links = ("name",)
    list_editable = ("order", "is_active", "show_on_home")
    list_filter = ("is_active", "kind")
    search_fields = ("name",)
    fields = ("name", "logo", "kind", "website", "order", "is_active", "show_on_home")

    @admin.display(description="لوگو", boolean=True)
    def has_logo(self, obj):
        return bool(obj.logo)
