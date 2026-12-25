from django.db import models

from apps.core.mixins import ImageOptimizeMixin, OrderedActive
from apps.core.upload import UploadTo
from apps.core.validators import validate_image_file, validate_pdf_file


class Certificate(ImageOptimizeMixin, OrderedActive):
    """گواهینامه یا استاندارد. فقط مدارک معتبر و تأییدشده را اضافه و فعال کنید."""

    optimize_fields = ("image",)

    title = models.CharField(
        "عنوان مدرک",
        max_length=150,
        help_text="دقیقاً مطابق خود مدرک. تا زمانی که مدرک معتبر دریافت نشده، چیزی ثبت نکنید.",
    )
    description = models.CharField("توضیح کوتاه", max_length=300, blank=True)
    image = models.ImageField(
        "تصویر مدرک",
        upload_to=UploadTo("certificates"),
        blank=True,
        validators=[validate_image_file],
        help_text="تصویر اسکن یا عکس مدرک.",
    )
    file = models.FileField(
        "فایل PDF مدرک",
        upload_to=UploadTo("certificates"),
        blank=True,
        validators=[validate_pdf_file],
        help_text="اختیاری؛ فقط اگر انتشار فایل مجاز است. حداکثر ۱۰ مگابایت.",
    )
    valid_until = models.DateField(
        "اعتبار تا (تاریخ میلادی)",
        null=True,
        blank=True,
        help_text="اختیاری. پس از این تاریخ مدرک به‌طور خودکار از سایت برداشته می‌شود.",
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "گواهینامه / استاندارد"
        verbose_name_plural = "گواهینامه‌ها و استانداردها"

    def __str__(self):
        return self.title
