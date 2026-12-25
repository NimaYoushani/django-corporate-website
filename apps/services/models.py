from django.db import models
from django.urls import reverse

from apps.core.icons import ICON_CHOICES
from apps.core.mixins import ImageOptimizeMixin, OrderedActive, SEOFields, Timestamped
from apps.core.upload import UploadTo
from apps.core.validators import validate_image_file


class Service(ImageOptimizeMixin, OrderedActive, SEOFields, Timestamped):
    """یک خدمت شرکت (تعمیرات کانتینر، شست‌وشو، ایاب‌وذهاب پرسنل، ...)."""

    optimize_fields = ("image", "banner_image")

    title = models.CharField("عنوان خدمت", max_length=150)
    slug = models.SlugField(
        "نشانی لاتین (Slug)",
        max_length=100,
        unique=True,
        help_text="کوتاه و با حروف لاتین، مثلاً container-repair. بعد از انتشار تغییر ندهید.",
    )
    eyebrow = models.CharField(
        "برچسب کوچک بالای عنوان", max_length=40, blank=True, help_text="مثلاً: تعمیرات"
    )
    chip_label = models.CharField(
        "عنوان کوتاه (نشان‌های بنر صفحهٔ اصلی)",
        max_length=80,
        blank=True,
        help_text="اختیاری. اگر خالی باشد از عنوان خدمت استفاده می‌شود.",
    )
    icon = models.CharField("آیکن", max_length=30, choices=ICON_CHOICES, default="wrench")
    summary = models.CharField(
        "خلاصه (کارت صفحهٔ اصلی)",
        max_length=300,
        blank=True,
        help_text="یک یا دو جمله. حروف لاتین (مثل DC یا Open Top) خودکار درست نمایش داده می‌شوند.",
    )
    description = models.TextField(
        "توضیح (صفحهٔ خدمات)", blank=True, help_text="هر خط (Enter) یک بند جدا می‌شود."
    )
    sub_label = models.CharField(
        "عنوان فهرست زیر توضیح",
        max_length=80,
        blank=True,
        help_text="مثلاً: انواع کانتینر تحت پوشش. فهرست از «موارد فهرست خدمت» پایین همین صفحه ساخته می‌شود.",
    )
    details = models.TextField(
        "شرح کامل (صفحهٔ جزئیات)",
        blank=True,
        help_text=(
            "اختیاری. فقط اگر این بخش پر شود، برای خدمت یک صفحهٔ جزئیات مستقل ساخته می‌شود. "
            "هر خط (Enter) یک بند جدا می‌شود. متن را از کارفرما دریافت کنید؛ چیزی از خودتان ننویسید."
        ),
    )
    image = models.ImageField(
        "تصویر شاخص",
        upload_to=UploadTo("services"),
        blank=True,
        validators=[validate_image_file],
        help_text="نسبت پیشنهادی ۱۶ به ۹ (مثلاً ۹۶۰×۵۴۰).",
    )
    banner_image = models.ImageField(
        "تصویر عریض صفحهٔ خدمات",
        upload_to=UploadTo("services"),
        blank=True,
        validators=[validate_image_file],
        help_text="اختیاری. اگر خالی باشد در صفحهٔ خدمات هم از «تصویر شاخص» استفاده می‌شود.",
    )
    image_alt = models.CharField(
        "متن جایگزین تصویر (alt)",
        max_length=150,
        blank=True,
        help_text="توضیح کوتاه تصویر برای دسترس‌پذیری و سئو. اگر خالی باشد عنوان خدمت استفاده می‌شود.",
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "خدمت"
        verbose_name_plural = "خدمات"

    def __str__(self):
        return self.title

    @property
    def has_detail(self):
        return bool((self.details or "").strip())

    def get_absolute_url(self):
        if self.has_detail:
            return reverse("services:detail", kwargs={"slug": self.slug})
        return "%s#%s" % (reverse("services:list"), self.slug)

    @property
    def image_url(self):
        return self.image.url if self.image else ""

    @property
    def page_image_url(self):
        if self.banner_image:
            return self.banner_image.url
        return self.image_url

    @property
    def alt_text(self):
        return self.image_alt or self.title

    @property
    def short_title(self):
        return self.chip_label or self.title


class ServiceChip(models.Model):
    """یک مورد از فهرست زیر توضیح خدمت (مثلاً نوع کانتینر یا نام شرکت همکار)."""

    service = models.ForeignKey(
        "services.Service", on_delete=models.CASCADE, related_name="chips", verbose_name="خدمت"
    )
    text = models.CharField("عنوان", max_length=100)
    latin_text = models.CharField(
        "نام لاتین / اختصار", max_length=60, blank=True, help_text="مثلاً: Dry · DC"
    )
    icon = models.CharField("آیکن", max_length=30, choices=ICON_CHOICES, blank=True)
    show_on_home = models.BooleanField(
        "نمایش در بخش «انواع کانتینر» صفحهٔ اصلی",
        default=False,
        help_text="فقط برای انواع کانتینر تأییدشده روشن شود.",
    )
    order = models.PositiveIntegerField("ترتیب نمایش", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "مورد فهرست خدمت"
        verbose_name_plural = "موارد فهرست خدمت"

    def __str__(self):
        return self.text


class ServiceFeature(OrderedActive):
    """نکتهٔ برجسته در نوار زیر بنر صفحهٔ خدمات."""

    title = models.CharField("عنوان", max_length=120)
    icon = models.CharField("آیکن", max_length=30, choices=ICON_CHOICES, default="circle-check")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "نکتهٔ برجستهٔ صفحهٔ خدمات"
        verbose_name_plural = "نکات برجستهٔ صفحهٔ خدمات"

    def __str__(self):
        return self.title
