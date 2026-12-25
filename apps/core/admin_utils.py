from django.contrib import admin
from django.utils import timezone

from .utils.jalali import format_jalali


def jalali_column(field, description):
    """ستون تاریخ شمسی برای list_display در پنل مدیریت (قابل مرتب‌سازی)."""

    @admin.display(description=description, ordering=field)
    def column(self, obj):
        value = getattr(obj, field)
        if not value:
            return "-"
        if hasattr(value, "tzinfo") and timezone.is_aware(value):
            value = timezone.localtime(value)
        return format_jalali(value, with_time=hasattr(value, "hour"))

    return column
