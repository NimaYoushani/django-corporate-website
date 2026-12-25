from django.db import models
from django.urls import reverse

from apps.core.mixins import ImageOptimizeMixin, OrderedActive, SEOFields, Timestamped
from apps.core.upload import UploadTo
from apps.core.validators import validate_image_file
from apps.partners.models import is_wide_logo


class ProjectCategory(models.Model):
    """دسته‌بندی پروژه‌ها (برای دکمه‌های فیلتر صفحهٔ پروژه‌ها)."""

    title = models.CharField("عنوان دسته‌بندی", max_length=80)
    slug = models.SlugField(
        "نشانی لاتین (Slug)", max_length=60, unique=True, help_text="کوتاه و با حروف لاتین، مثلاً container-repair."
    )
    order = models.PositiveIntegerField("ترتیب نمایش", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "دسته‌بندی پروژه"
        verbose_name_plural = "دسته‌بندی‌های پروژه"

    def __str__(self):
        return self.title


class Project(ImageOptimizeMixin, OrderedActive, SEOFields, Timestamped):
    """یک پروژه یا سابقهٔ همکاری. تاریخ، محل، شرح و عکس هر مورد را از کارفرما بگیرید."""

    optimize_fields = ("cover_image", "logo")

    title = models.CharField("عنوان پروژه / مجموعه", max_length=200)
    slug = models.SlugField(
        "نشانی لاتین (Slug)",
        max_length=100,
        unique=True,
        help_text="کوتاه و با حروف لاتین، مثلاً parsian-part. بعد از انتشار تغییر ندهید.",
    )
    category = models.ForeignKey(
        "projects.ProjectCategory",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects",
        verbose_name="دسته‌بندی",
    )
    partner = models.ForeignKey(
        "partners.Partner",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="projects",
        verbose_name="مشتری / همکار مرتبط",
        help_text="اختیاری. اگر انتخاب شود و برای پروژه لوگوی جدا ننهاده باشید، لوگوی آن مجموعه نمایش داده می‌شود.",
    )
    summary = models.CharField("خلاصه (کارت پروژه)", max_length=300, blank=True)
    description = models.TextField(
        "شرح پروژه",
        blank=True,
        help_text=(
            "اختیاری. اگر شرح یا تصویر گالری وجود داشته باشد برای پروژه صفحهٔ جزئیات ساخته می‌شود. "
            "هر خط (Enter) یک بند جدا می‌شود."
        ),
    )
    cover_image = models.ImageField(
        "تصویر شاخص (عکس پروژه)",
        upload_to=UploadTo("projects"),
        blank=True,
        validators=[validate_image_file],
        help_text="عکس واقعی پروژه (نسبت پیشنهادی ۱۶ به ۹). اگر خالی باشد، لوگو یا نشان پیش‌فرض نمایش داده می‌شود.",
    )
    logo = models.ImageField(
        "لوگوی اختصاصی",
        upload_to=UploadTo("projects"),
        blank=True,
        width_field="logo_width",
        height_field="logo_height",
        validators=[validate_image_file],
        help_text="اختیاری؛ اگر خالی باشد از لوگوی «مشتری / همکار مرتبط» استفاده می‌شود.",
    )
    logo_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    logo_height = models.PositiveIntegerField(null=True, blank=True, editable=False)
    location = models.CharField("محل اجرا", max_length=120, blank=True, help_text="اختیاری.")
    period = models.CharField(
        "بازهٔ زمانی", max_length=80, blank=True, help_text="اختیاری؛ متن آزاد، مثلاً: ۱۴۰۲ تا ۱۴۰۴."
    )
    show_on_home = models.BooleanField("نمایش در صفحهٔ اصلی", default=False)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "پروژه / سابقهٔ کاری"
        verbose_name_plural = "پروژه‌ها و سوابق کاری"

    def __str__(self):
        return self.title

    @property
    def has_detail(self):
        # با prefetch_related("images") بدون کوئری اضافه کار می‌کند
        return bool((self.description or "").strip()) or len(self.images.all()) > 0

    def get_absolute_url(self):
        return reverse("projects:detail", kwargs={"slug": self.slug})

    def get_logo(self):
        """لوگوی قابل نمایش (اختصاصی یا از مشتری/همکار مرتبط) یا None."""
        if self.logo:
            return {
                "url": self.logo.url,
                "wide": is_wide_logo(self.logo_width, self.logo_height),
                "width": self.logo_width,
                "height": self.logo_height,
            }
        partner = self.partner
        if partner is not None and partner.logo:
            return {
                "url": partner.logo.url,
                "wide": partner.logo_is_wide,
                "width": partner.logo_width,
                "height": partner.logo_height,
            }
        return None

    @property
    def card_image_url(self):
        if self.cover_image:
            return self.cover_image.url
        logo = self.get_logo()
        return logo["url"] if logo else ""


class ProjectImage(ImageOptimizeMixin):
    """تصاویر گالری یک پروژه."""

    optimize_fields = ("image",)

    project = models.ForeignKey(
        "projects.Project", on_delete=models.CASCADE, related_name="images", verbose_name="پروژه"
    )
    image = models.ImageField("تصویر", upload_to=UploadTo("projects"), validators=[validate_image_file])
    alt_text = models.CharField(
        "متن جایگزین (alt)", max_length=150, blank=True, help_text="توضیح کوتاه تصویر برای دسترس‌پذیری و سئو."
    )
    order = models.PositiveIntegerField("ترتیب نمایش", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "تصویر پروژه"
        verbose_name_plural = "تصاویر پروژه"

    def __str__(self):
        return self.alt_text or "تصویر %s" % self.pk
