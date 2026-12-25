from django.db import models
from django.templatetags.static import static

from .defaults import (
    DEFAULT_ABOUT_TEXT,
    DEFAULT_ACTIVITY_AREA,
    DEFAULT_ACTIVITY_FIELD,
    DEFAULT_ADDRESS,
    DEFAULT_CTA_TEXT,
    DEFAULT_CTA_TITLE,
    DEFAULT_FOOTER_TEXT,
    DEFAULT_HERO_ALT,
    DEFAULT_HERO_EYEBROW,
    DEFAULT_HERO_LEAD,
    DEFAULT_HERO_TITLE,
    DEFAULT_HOME_ABOUT_TEXT,
    DEFAULT_HOME_ABOUT_TITLE,
    DEFAULT_HOME_HIGHLIGHTS,
    DEFAULT_META_DESCRIPTION,
    DEFAULT_NAME_EN,
    DEFAULT_NAME_FA,
    DEFAULT_VISION_INTRO,
    DEFAULT_VISION_NOTE,
)
from .icons import ICON_CHOICES
from .mixins import ImageOptimizeMixin, OrderedActive, SEOFields
from .upload import UploadTo
from .validators import validate_https_url, validate_image_file


class SiteSettings(ImageOptimizeMixin):
    """تنظیمات و اطلاعات پایهٔ شرکت (فقط یک رکورد دارد)."""

    optimize_fields = ("logo", "hero_image", "cta_banner_image", "services_banner_image", "default_og_image")

    # --- هویت شرکت ---
    name_fa = models.CharField("نام فارسی شرکت", max_length=120, default=DEFAULT_NAME_FA)
    name_en = models.CharField("نام انگلیسی شرکت", max_length=120, default=DEFAULT_NAME_EN)
    short_name = models.CharField("نام اختصاری", max_length=30, blank=True, default="SSC")
    founded_year = models.PositiveSmallIntegerField("سال تأسیس (شمسی)", default=1393)
    registration_number = models.CharField(
        "شماره ثبت",
        max_length=30,
        blank=True,
        default="15058",
        help_text="شمارهٔ درج‌شده روی سربرگ. پیش از انتشار با کارفرما کنترل شود.",
    )
    show_registration_number = models.BooleanField(
        "نمایش شماره ثبت در صفحهٔ «درباره ما»",
        default=False,
        help_text="تا زمانی که شماره ثبت تأیید نهایی نشده، خاموش بماند.",
    )
    headquarters = models.CharField("دفتر مرکزی (شهر)", max_length=80, default="بندرعباس")
    activity_area = models.CharField("محدودهٔ فعالیت", max_length=200, blank=True, default=DEFAULT_ACTIVITY_AREA)
    activity_field = models.CharField("زمینهٔ فعالیت", max_length=200, blank=True, default=DEFAULT_ACTIVITY_FIELD)
    logo = models.ImageField(
        "لوگوی سایت",
        upload_to=UploadTo("site"),
        blank=True,
        width_field="logo_width",
        height_field="logo_height",
        validators=[validate_image_file],
        help_text="اختیاری. اگر خالی باشد لوگوی پیش‌فرض سایت نمایش داده می‌شود. PNG شفاف یا با زمینهٔ سرمه‌ای پیشنهاد می‌شود.",
    )
    logo_width = models.PositiveIntegerField(null=True, blank=True, editable=False)
    logo_height = models.PositiveIntegerField(null=True, blank=True, editable=False)

    # --- اطلاعات تماس ---
    address = models.CharField("نشانی", max_length=255, blank=True, default=DEFAULT_ADDRESS)
    postal_code = models.CharField("کدپستی", max_length=20, blank=True, default="79153-13715")
    phone = models.CharField("تلفن دفتر", max_length=30, blank=True, default="07633686562")
    mobile = models.CharField("موبایل", max_length=30, blank=True, default="09302702239")
    email = models.EmailField("ایمیل رسمی", blank=True, default="sscaspian0098@gmail.com")
    domain = models.CharField("دامنه (برای نمایش در فوتر)", max_length=100, blank=True, default="sscaspian.com")
    map_embed_url = models.URLField(
        "نشانی نقشه (embed)",
        max_length=600,
        blank=True,
        validators=[validate_https_url],
        help_text=(
            "اختیاری. فقط پس از دریافت موقعیت دقیق: لینک «اشتراک‌گذاری ← جاسازی نقشه» (Embed) را "
            "از گوگل‌مپس/نشان/OpenStreetMap اینجا بگذارید. اگر خالی باشد بخش نقشه نمایش داده نمی‌شود."
        ),
    )
    contact_form_enabled = models.BooleanField(
        "فعال بودن فرم تماس",
        default=True,
        help_text="اگر خاموش شود فقط اطلاعات تماس نمایش داده می‌شود.",
    )
    contact_notify_email = models.EmailField(
        "ایمیل دریافت اعلان پیام‌های فرم تماس",
        blank=True,
        help_text="اختیاری. فقط وقتی کار می‌کند که ارسال ایمیل (SMTP) در فایل .env تنظیم شده باشد. اگر خالی باشد از «ایمیل رسمی» استفاده می‌شود.",
    )

    # --- بنر صفحهٔ اصلی ---
    hero_eyebrow = models.CharField("برچسب بالای عنوان بنر", max_length=120, blank=True, default=DEFAULT_HERO_EYEBROW)
    hero_title = models.CharField(
        "عنوان بنر اصلی",
        max_length=200,
        default=DEFAULT_HERO_TITLE,
        help_text="عبارتی که باید رنگ تأکیدی بگیرد را داخل [ ] بگذارید؛ مثلاً: خدمات تخصصی [دریایی، بندری] و پشتیبانی کانتینر",
    )
    hero_lead = models.TextField("متن زیر عنوان بنر", blank=True, default=DEFAULT_HERO_LEAD)
    hero_image = models.ImageField(
        "تصویر بنر اصلی",
        upload_to=UploadTo("site"),
        blank=True,
        validators=[validate_image_file],
        help_text="اختیاری. اگر خالی باشد تصویر پیش‌فرض طراحی نمایش داده می‌شود. نسبت پیشنهادی حدود ۴ به ۳.",
    )
    hero_image_alt = models.CharField(
        "متن جایگزین تصویر بنر (alt)",
        max_length=150,
        blank=True,
        help_text="توضیح کوتاه آنچه در عکس بنر دیده می‌شود (برای دسترس‌پذیری و سئو). با عوض‌کردن عکس، این متن را هم به‌روز کنید.",
    )
    cta_title = models.CharField("عنوان بنر «ارتباط با ما» (پایین صفحات)", max_length=120, blank=True, default=DEFAULT_CTA_TITLE)
    cta_text = models.TextField("متن بنر «ارتباط با ما» (نسخهٔ موبایل)", blank=True, default=DEFAULT_CTA_TEXT)
    cta_banner_image = models.ImageField(
        "تصویر بنر «ارتباط با ما» (دسکتاپ)",
        upload_to=UploadTo("site"),
        blank=True,
        validators=[validate_image_file],
        help_text="اختیاری. بنر عریض (حدود ۱۵۳۶×۲۶۷). اگر خالی باشد بنر پیش‌فرض طراحی نمایش داده می‌شود.",
    )

    # --- صفحهٔ اصلی: معرفی کوتاه ---
    home_about_title = models.CharField("عنوان بخش معرفی در صفحهٔ اصلی", max_length=150, default=DEFAULT_HOME_ABOUT_TITLE)
    home_about_text = models.TextField(
        "متن معرفی کوتاه در صفحهٔ اصلی",
        blank=True,
        default=DEFAULT_HOME_ABOUT_TEXT,
        help_text="هر خط (Enter) یک بند جدا می‌شود.",
    )
    home_highlights = models.TextField(
        "نکات برجستهٔ بخش معرفی (تیک‌دارها)",
        blank=True,
        default=DEFAULT_HOME_HIGHLIGHTS,
        help_text="هر مورد در یک خط.",
    )

    # --- صفحهٔ درباره ما ---
    about_text = models.TextField(
        "متن صفحهٔ «درباره ما»",
        blank=True,
        default=DEFAULT_ABOUT_TEXT,
        help_text="هر خط (Enter) یک بند جدا می‌شود.",
    )
    history_text = models.TextField(
        "تاریخچه و مسیر رشد",
        blank=True,
        help_text="اختیاری. پس از دریافت متن از کارفرما؛ اگر خالی باشد این بخش نمایش داده نمی‌شود.",
    )
    mission_text = models.TextField(
        "مأموریت شرکت",
        blank=True,
        help_text="اختیاری. اگر خالی باشد این بخش نمایش داده نمی‌شود.",
    )
    vision_intro = models.CharField("مقدمهٔ بخش چشم‌انداز توسعه", max_length=300, blank=True, default=DEFAULT_VISION_INTRO)
    vision_note = models.CharField(
        "یادداشت زیر چشم‌انداز توسعه",
        max_length=300,
        blank=True,
        default=DEFAULT_VISION_NOTE,
        help_text="تا زمانی که کارفرما تأیید نکرده، این حوزه‌ها را «خدمات جاری» معرفی نکنید.",
    )

    # --- صفحهٔ خدمات ---
    services_banner_image = models.ImageField(
        "تصویر بنر صفحهٔ خدمات",
        upload_to=UploadTo("site"),
        blank=True,
        validators=[validate_image_file],
        help_text="اختیاری. اگر خالی باشد تصویر پیش‌فرض طراحی نمایش داده می‌شود.",
    )

    # --- فوتر و سئو ---
    footer_text = models.TextField("متن معرفی در فوتر", blank=True, default=DEFAULT_FOOTER_TEXT)
    default_meta_description = models.CharField(
        "توضیحات متای پیش‌فرض سایت", max_length=200, blank=True, default=DEFAULT_META_DESCRIPTION
    )
    default_og_image = models.ImageField(
        "تصویر پیش‌فرض اشتراک‌گذاری (Open Graph)",
        upload_to=UploadTo("site"),
        blank=True,
        validators=[validate_image_file],
        help_text="اختیاری؛ تصویر پیش‌نمایش لینک سایت در شبکه‌های اجتماعی. اگر خالی باشد از لوگو استفاده می‌شود.",
    )

    updated_at = models.DateTimeField("آخرین ویرایش", auto_now=True)

    class Meta:
        verbose_name = "تنظیمات سایت"
        verbose_name_plural = "تنظیمات سایت"

    def __str__(self):
        return self.name_fa

    def save(self, *args, **kwargs):
        self.pk = 1  # فقط یک رکورد تنظیمات وجود دارد
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj

    # --- نشانی تصاویر (در نبود فایل بارگذاری‌شده، تصویر پیش‌فرض طراحی) ---
    @property
    def logo_url(self):
        return self.logo.url if self.logo else static("img/logo.png")

    @property
    def logo_attr_width(self):
        return self.logo_width if self.logo and self.logo_width else 600

    @property
    def logo_attr_height(self):
        return self.logo_height if self.logo and self.logo_height else 337

    @property
    def hero_image_url(self):
        return self.hero_image.url if self.hero_image else static("img/hero.webp")

    @property
    def hero_alt(self):
        if self.hero_image_alt:
            return self.hero_image_alt
        return self.name_fa if self.hero_image else DEFAULT_HERO_ALT

    @property
    def cta_banner_url(self):
        return self.cta_banner_image.url if self.cta_banner_image else static("img/cta-banner.webp")

    @property
    def services_banner_url(self):
        return self.services_banner_image.url if self.services_banner_image else static("img/services-banner.webp")

    @property
    def og_image_url(self):
        return self.default_og_image.url if self.default_og_image else static("img/logo.png")


class PageSEO(ImageOptimizeMixin, SEOFields):
    """عنوان و توضیحات سئوی هر صفحهٔ ثابت سایت."""

    optimize_fields = ("og_image",)

    page = models.CharField(
        "صفحه",
        max_length=30,
        unique=True,
        choices=[
            ("home", "صفحهٔ اصلی"),
            ("about", "درباره ما"),
            ("services", "خدمات"),
            ("projects", "پروژه‌ها و سوابق کاری"),
            ("partners", "مشتریان و همکاران"),
            ("certificates", "گواهینامه‌ها و استانداردها"),
            ("contact", "تماس با ما"),
        ],
    )
    og_image = models.ImageField(
        "تصویر اشتراک‌گذاری (Open Graph)",
        upload_to=UploadTo("seo"),
        blank=True,
        validators=[validate_image_file],
        help_text="اختیاری؛ تصویر پیش‌نمایش لینک این صفحه در شبکه‌های اجتماعی (پیشنهادی: ۱۲۰۰×۶۳۰).",
    )

    class Meta:
        ordering = ["id"]
        verbose_name = "سئوی صفحه"
        verbose_name_plural = "سئوی صفحات"

    def __str__(self):
        return self.get_page_display()


class Advantage(OrderedActive):
    """مزیت رقابتی (صفحهٔ اصلی و صفحهٔ «درباره ما»)."""

    title = models.CharField("عنوان", max_length=100)
    text = models.CharField("توضیح کوتاه", max_length=250, blank=True)
    icon = models.CharField("آیکن", max_length=30, choices=ICON_CHOICES, default="circle-check")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "مزیت رقابتی"
        verbose_name_plural = "مزیت‌های رقابتی"

    def __str__(self):
        return self.title


class VisionItem(OrderedActive):
    """یکی از حوزه‌های چشم‌انداز توسعهٔ شرکت (صفحهٔ «درباره ما»)."""

    title = models.CharField("عنوان", max_length=200)
    icon = models.CharField("آیکن", max_length=30, choices=ICON_CHOICES, default="compass")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "محور چشم‌انداز توسعه"
        verbose_name_plural = "محورهای چشم‌انداز توسعه"

    def __str__(self):
        return self.title
