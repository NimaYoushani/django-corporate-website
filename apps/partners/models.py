from django.db import models

from apps.core.mixins import ImageOptimizeMixin, OrderedActive
from apps.core.upload import UploadTo
from apps.core.validators import validate_image_file


def is_wide_logo(width, height):
    """لوگوهای عریض (نسبت بیش از ۲٫۲) با کلاس wide در CSS نمایش داده می‌شوند."""
    return bool(width and height and float(width) / float(height) >= 2.2)


class Partner(ImageOptimizeMixin, OrderedActive):
    """مشتری یا مجموعهٔ همکار. نام و لوگو فقط پس از تأیید و اجازهٔ آن مجموعه منتشر شود."""

    optimize_fields = ("logo",)

    name = models.CharField("نام مجموعه", max_length=150)
    logo = models.ImageField(
        "لوگو",
        upload_to=UploadTo("partners"),
        blank=True,
        width_field="logo_width",
        height_field="logo_height",
        validators=[validate_image_file],
        help_text="نسخهٔ باکیفیت (ترجیحاً PNG شفاف). اگر لوگو ندارید خالی بگذارید تا فقط نام نمایش داده شود.",
    )
    logo_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    logo_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    kind = models.CharField(
        "نوع رابطه",
        max_length=20,
        blank=True,
        choices=[("customer", "مشتری"), ("partner", "همکار"), ("other", "سایر")],
        help_text="اختیاری. فقط پس از تأیید کارفرما پر شود؛ اگر پر شود زیر نام نمایش داده می‌شود.",
    )
    website = models.URLField(
        "وب‌سایت", max_length=300, blank=True, help_text="اختیاری؛ فقط اگر ارائه و تأیید شده باشد."
    )
    show_on_home = models.BooleanField("نمایش در صفحهٔ اصلی", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "مشتری / همکار"
        verbose_name_plural = "مشتریان و همکاران"

    def __str__(self):
        return self.name

    @property
    def logo_is_wide(self):
        return is_wide_logo(self.logo_width, self.logo_height)
