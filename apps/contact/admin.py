from django.contrib import admin
from django.utils.html import format_html

from apps.core.admin_utils import jalali_column

from .models import ContactMessage

_STATUS_COLORS = {"new": "#b42318", "reviewed": "#b54708", "answered": "#067647"}


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("subject", "name", "company", "phone", "status_badge", "created_jalali")
    list_display_links = ("subject", "name")
    list_filter = ("status", "created_at")
    search_fields = ("name", "company", "phone", "email", "subject", "message")
    list_per_page = 30
    actions = ["mark_reviewed", "mark_answered"]
    fields = (
        "status",
        "admin_note",
        "name",
        "company",
        "phone",
        "email",
        "subject",
        "message",
        "created_jalali",
    )
    readonly_fields = ("name", "company", "phone", "email", "subject", "message", "created_jalali")

    created_jalali = jalali_column("created_at", "زمان ارسال")

    @admin.display(description="وضعیت", ordering="status")
    def status_badge(self, obj):
        return format_html(
            '<b style="color:{}">{}</b>', _STATUS_COLORS.get(obj.status, "#475467"), obj.get_status_display()
        )

    def has_add_permission(self, request):
        return False  # پیام‌ها فقط از فرم سایت ثبت می‌شوند

    @admin.action(description="علامت‌گذاری به‌عنوان «بررسی‌شده»")
    def mark_reviewed(self, request, queryset):
        queryset.update(status="reviewed")

    @admin.action(description="علامت‌گذاری به‌عنوان «پاسخ داده‌شده»")
    def mark_answered(self, request, queryset):
        queryset.update(status="answered")
