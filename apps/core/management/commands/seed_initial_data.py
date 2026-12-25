"""بارگذاری محتوای اولیهٔ سایت از روی طراحی تأییدشده و سند نیازمندی‌ها.

- اجرای دوباره امن است: فقط مواردی که وجود ندارند ساخته می‌شوند و ویرایش‌های مدیر دست نمی‌خورد.
- هیچ گواهینامه‌ای ساخته نمی‌شود (مدرک معتبر باید از کارفرما دریافت شود).
- نام مشتریان و لوگوها همان‌هایی‌اند که در طراحی آمده‌اند؛ پیش از انتشار باید کارفرما تأیید کند.
"""
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import Advantage, PageSEO, SiteSettings, VisionItem
from apps.core.seo import PAGE_DEFAULTS
from apps.partners.models import Partner
from apps.projects.models import Project, ProjectCategory
from apps.services.models import Service, ServiceChip, ServiceFeature

SEED_DIR = Path(__file__).resolve().parents[2] / "seed"

SERVICES = [
    {
        "slug": "container-repair",
        "order": 10,
        "title": "تعمیرات انواع کانتینر",
        "eyebrow": "تعمیرات",
        "chip_label": "تعمیرات انواع کانتینر",
        "icon": "wrench",
        "summary": "تعمیرات کانتینرهای خشک (DC)، یخچالی (RF)، Open Top و Flat Rack با بهره‌گیری از تجهیزات مدرن و تیم متخصص.",
        "description": (
            "تعمیرات تخصصی کانتینر با بهره‌گیری از تجهیزات مدرن و تیم متخصص، برای شرکت‌های خدمات دریایی و "
            "بندری و شرکت‌های کشتیرانی دولتی."
        ),
        "sub_label": "انواع کانتینر تحت پوشش",
        "image_alt": "تعمیرات انواع کانتینر",
        "images": {"image": "service-repair.webp"},
        "chips": [
            {"text": "خشک", "latin_text": "Dry · DC", "icon": "container", "show_on_home": True},
            {"text": "یخچالی", "latin_text": "Reefer · RF", "icon": "container", "show_on_home": True},
            {"text": "اوپن تاپ", "latin_text": "Open Top", "icon": "container", "show_on_home": True},
            {"text": "فلت رک", "latin_text": "Flat Rack", "icon": "container", "show_on_home": True},
        ],
    },
    {
        "slug": "container-washing",
        "order": 20,
        "title": "شست‌وشوی کانتینر",
        "eyebrow": "شست‌وشو",
        "chip_label": "شست‌وشوی کانتینر",
        "icon": "shower-head",
        "summary": "شست‌وشوی حرفه‌ای کانتینرهای خشک، یخچالی و سایر انواع کانتینر.",
        "description": (
            "شست‌وشوی حرفه‌ای کانتینرهای خشک، یخچالی و سایر انواع کانتینر، با هدف افزایش عمر مفید کانتینر و "
            "تحویل سریع و باکیفیت."
        ),
        "sub_label": "",
        "image_alt": "شست‌وشوی کانتینر",
        "images": {"image": "service-washing.webp"},
        "chips": [
            {"text": "کانتینر خشک", "icon": "droplets"},
            {"text": "کانتینر یخچالی", "icon": "droplets"},
            {"text": "سایر انواع کانتینر", "icon": "droplets"},
        ],
    },
    {
        "slug": "personnel-transport",
        "order": 30,
        "title": "سرویس و ایاب‌وذهاب پرسنل",
        "eyebrow": "ایاب‌وذهاب",
        "chip_label": "حمل‌ونقل و ایاب‌وذهاب پرسنل",
        "icon": "bus",
        "summary": "ارائه خدمات سرویس رفت‌وآمد کارکنان شرکت‌ها با ناوگان مجهز و ایمن.",
        "description": (
            "ارائه خدمات سرویس رفت‌وآمد کارکنان شرکت‌ها با ناوگان مجهز و ایمن، برای شرکت‌های فعال در حوزه "
            "خدمات دریایی و بندری."
        ),
        "sub_label": "شرکت‌های همکار در این خدمت",
        "image_alt": "سرویس و ایاب‌وذهاب پرسنل",
        "images": {"image": "service-transport.webp", "banner_image": "service-transport-banner.webp"},
        "chips": [
            {"text": "آریا بنادر ایرانیان"},
            {"text": "کاوه"},
            {"text": "هوپاد دریا"},
        ],
    },
]

SERVICE_FEATURES = [
    ("تعمیرات تخصصی انواع کانتینر", "wrench"),
    ("شست‌وشوی حرفه‌ای کانتینرها", "shower-head"),
    ("افزایش عمر مفید کانتینر", "shield-check"),
    ("تحویل سریع و باکیفیت", "timer"),
]

ADVANTAGES = [
    ("کیفیت", "تمرکز بر کیفیت در اجرای هر خدمت.", "award"),
    ("سرعت ارائه خدمات", "تحویل سریع و باکیفیت.", "timer"),
    ("استاندارد بالای کار", "اجرای کار بر پایه استانداردهای بالا.", "shield-check"),
    ("مهارت و تخصص", "تیم متخصص و تجهیزات مدرن.", "hard-hat"),
]

# محورهای «چشم‌انداز توسعه»؛ جهت‌گیری آتی‌اند و جزو خدمات جاری نیستند.
VISION_ITEMS = [
    ("خدمات دریایی و بندری و پشتیبانی کانتینر", "ship"),
    ("صادرات مواد و محصولات نفتی و پتروشیمی", "fuel"),
    ("ساخت‌وسازهای عمرانی و انبوه‌سازی", "building-2"),
    ("پایانه حمل‌ونقل درون‌شهری برای ایاب‌وذهاب پرسنل شرکت‌های مختلف", "bus"),
]

PROJECT_CATEGORIES = [
    ("container-repair", "تعمیرات کانتینر"),
    ("personnel-transport", "ایاب‌وذهاب پرسنل"),
    ("collaboration", "سابقه همکاری"),
]

# (نام، فایل لوگو یا None)
PARTNERS = [
    ("آریا بنادر ایرانیان", "logo-aria-bandar.png"),
    ("هوپاد دریا", "logo-hoopad-darya.png"),
    ("کاوه", "logo-kaveh.png"),
    ("پارسیان پارت خاورمیانه", "logo-parsian-part.png"),
    ("سهند", None),
    ("بتا", None),
    ("ارتقا گستر", None),
    ("تایدواتر", None),
    ("انرژی اتمی", None),
    ("اداره بنادر و دریانوردی استان", None),
]

# (slug، عنوان، نام مشتری/همکار مرتبط، slug دسته‌بندی، خلاصه، نمایش در صفحهٔ اصلی)
PROJECTS = [
    ("parsian-part-middle-east", "پارسیان پارت خاورمیانه", "پارسیان پارت خاورمیانه", "container-repair",
     "تعمیرات کانتینرهای خشک و یخچالی.", True),
    ("kaveh-marine-port-services", "شرکت خدمات دریایی و بندری کاوه", "کاوه", "container-repair",
     "تعمیرات کانتینر و سرویس ایاب‌وذهاب پرسنل.", True),
    ("aria-bandar-iranian", "آریا بنادر ایرانیان", "آریا بنادر ایرانیان", "personnel-transport",
     "سرویس و ایاب‌وذهاب پرسنل.", True),
    ("hoopad-darya", "هوپاد دریا", "هوپاد دریا", "personnel-transport",
     "شرکت خدمات نمایندگی کشتیرانی و دریایی هوپاد دریا؛ سرویس و ایاب‌وذهاب پرسنل.", False),
    ("sahand", "سهند", "سهند", "collaboration", "", False),
    ("beta", "بتا", "بتا", "collaboration", "", False),
    ("erteqa-gostar", "ارتقا گستر", "ارتقا گستر", "collaboration", "", False),
    ("tidewater", "تایدواتر", "تایدواتر", "collaboration", "", False),
    ("atomic-energy", "انرژی اتمی", "انرژی اتمی", "collaboration", "", False),
    ("provincial-ports-maritime", "اداره بنادر و دریانوردی استان", "اداره بنادر و دریانوردی استان",
     "collaboration", "", False),
]


def seed_file(name):
    """فایل تصویر همراه برنامه را برای انتساب به یک ImageField آماده می‌کند."""
    path = SEED_DIR / name
    return ContentFile(path.read_bytes(), name=name)


class Command(BaseCommand):
    help = "محتوای اولیهٔ سایت (خدمات، مزیت‌ها، مشتریان، سوابق کاری، سئوی صفحات) را بارگذاری می‌کند؛ اجرای دوباره امن است."

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-images",
            action="store_true",
            help="تصاویر نمونهٔ طراحی (عکس خدمات و لوگوی مشتریان) بارگذاری نشود.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        self.use_images = not options["no_images"]
        self.created = []

        site = SiteSettings.load()
        self.seed_services()
        self.seed_service_features()
        self.seed_simple(Advantage, ADVANTAGES, ("title", "text", "icon"), "مزیت رقابتی")
        self.seed_simple(VisionItem, VISION_ITEMS, ("title", "icon"), "محور چشم‌انداز")
        categories = self.seed_categories()
        partners = self.seed_partners()
        self.seed_projects(categories, partners)
        self.seed_page_seo(site)

        if self.created:
            for line in self.created:
                self.stdout.write("  + " + line)
        self.stdout.write(self.style.SUCCESS("داده‌های اولیه آماده است (%d مورد جدید)." % len(self.created)))
        self.stdout.write(
            "یادآوری: هیچ گواهینامه‌ای ساخته نشد؛ فقط مدارک معتبر و تأییدشده را از پنل مدیریت اضافه کنید."
        )

    # ---- helpers -----------------------------------------------------------------------------
    def build(self, model, lookup, values, images=None):
        """اگر رکورد وجود نداشت آن را (همراه با تصاویر) می‌سازد؛ (obj, created) برمی‌گرداند."""
        obj = model.objects.filter(**lookup).first()
        if obj is not None:
            return obj, False
        obj = model(**dict(lookup, **values))
        if self.use_images:
            for field_name, filename in (images or {}).items():
                setattr(obj, field_name, seed_file(filename))
        obj.save()
        self.created.append("%s: %s" % (model._meta.verbose_name, obj))
        return obj, True

    # ---- sections ----------------------------------------------------------------------------
    def seed_services(self):
        for item in SERVICES:
            values = {
                key: item[key]
                for key in ("order", "title", "eyebrow", "chip_label", "icon", "summary", "description",
                            "sub_label", "image_alt")
            }
            service, created = self.build(Service, {"slug": item["slug"]}, values, item["images"])
            if created:
                for position, chip in enumerate(item["chips"], start=1):
                    ServiceChip.objects.create(service=service, order=position * 10, **chip)

    def seed_service_features(self):
        if ServiceFeature.objects.exists():
            return
        for position, (title, icon) in enumerate(SERVICE_FEATURES, start=1):
            ServiceFeature.objects.create(title=title, icon=icon, order=position * 10)
        self.created.append("%d مورد نکتهٔ برجستهٔ صفحهٔ خدمات" % len(SERVICE_FEATURES))

    def seed_simple(self, model, rows, field_names, label):
        if model.objects.exists():
            return
        for position, row in enumerate(rows, start=1):
            model.objects.create(order=position * 10, **dict(zip(field_names, row)))
        self.created.append("%d مورد %s" % (len(rows), label))

    def seed_categories(self):
        result = {}
        for position, (slug, title) in enumerate(PROJECT_CATEGORIES, start=1):
            obj, _created = self.build(ProjectCategory, {"slug": slug}, {"title": title, "order": position * 10})
            result[slug] = obj
        return result

    def seed_partners(self):
        result = {}
        for position, (name, logo) in enumerate(PARTNERS, start=1):
            obj, _created = self.build(
                Partner,
                {"name": name},
                {"order": position * 10, "show_on_home": True},
                {"logo": logo} if logo else None,
            )
            result[name] = obj
        return result

    def seed_projects(self, categories, partners):
        for position, (slug, title, partner_name, category_slug, summary, on_home) in enumerate(PROJECTS, start=1):
            self.build(
                Project,
                {"slug": slug},
                {
                    "title": title,
                    "order": position * 10,
                    "summary": summary,
                    "category": categories[category_slug],
                    "partner": partners[partner_name],
                    "show_on_home": on_home,
                },
            )

    def seed_page_seo(self, site):
        for page_key, (title, description) in PAGE_DEFAULTS.items():
            meta_title = title if page_key == "home" else "%s | %s" % (title, site.name_fa)
            obj, created = PageSEO.objects.get_or_create(
                page=page_key, defaults={"meta_title": meta_title[:70], "meta_description": description[:200]}
            )
            if created:
                self.created.append("سئوی صفحه: %s" % obj)
