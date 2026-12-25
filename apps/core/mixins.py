"""مدل‌های پایهٔ (abstract) مشترک بین اپلیکیشن‌ها."""
import logging
import os

from django.core.files.base import ContentFile
from django.db import models

from .utils.images import optimize_image_bytes

logger = logging.getLogger(__name__)

_EXT_BY_FORMAT = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}


class OrderedActive(models.Model):
    """ترتیب نمایش و وضعیت نمایش/عدم نمایش در سایت."""

    order = models.PositiveIntegerField(
        "ترتیب نمایش", default=0, db_index=True, help_text="عدد کمتر، بالاتر نمایش داده می‌شود."
    )
    is_active = models.BooleanField("نمایش در سایت", default=True)

    class Meta:
        abstract = True


class SEOFields(models.Model):
    meta_title = models.CharField(
        "عنوان سئو (Meta Title)",
        max_length=70,
        blank=True,
        help_text="اختیاری. اگر خالی بماند از عنوان خود صفحه استفاده می‌شود. حدود ۶۰ نویسه مناسب است.",
    )
    meta_description = models.CharField(
        "توضیحات متا (Meta Description)",
        max_length=200,
        blank=True,
        help_text="اختیاری. خلاصه‌ای ۱۲۰ تا ۱۶۰ نویسه‌ای که در نتایج گوگل نمایش داده می‌شود.",
    )

    class Meta:
        abstract = True


class Timestamped(models.Model):
    created_at = models.DateTimeField("تاریخ ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("آخرین ویرایش", auto_now=True)

    class Meta:
        abstract = True


class ImageOptimizeMixin(models.Model):
    """هنگام ذخیرهٔ تصویر جدید، آن را کوچک و بهینه می‌کند و EXIF (مثل موقعیت GPS) را حذف می‌کند.

    نام فیلدهای تصویر در ``optimize_fields`` فهرست می‌شود.
    """

    optimize_fields = ()
    optimize_max_side = 2000

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        for name in self.optimize_fields:
            self._optimize_image_field(name)
        super().save(*args, **kwargs)

    def _optimize_image_field(self, name):
        field_file = getattr(self, name, None)
        if not field_file or getattr(field_file, "_committed", True):
            return  # تصویر جدیدی بارگذاری نشده است
        try:
            field_file.file.seek(0)
            raw = field_file.file.read()
            field_file.file.seek(0)
            result = optimize_image_bytes(raw, max_side=self.optimize_max_side)
        except Exception:  # بهینه‌سازی اختیاری است؛ خطا نباید ذخیره را متوقف کند
            logger.exception("Image optimization failed for %s.%s", self.__class__.__name__, name)
            return
        if not result:
            return
        data, fmt = result
        base = os.path.splitext(os.path.basename(field_file.name))[0]
        new_name = base + _EXT_BY_FORMAT[fmt]
        # ContentFile needs a name, otherwise newer Django releases reset width/height fields
        field_file.save(new_name, ContentFile(data, name=new_name), save=False)
