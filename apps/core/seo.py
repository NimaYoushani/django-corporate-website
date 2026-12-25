"""ساخت عنوان، توضیحات و نشانی canonical/Open Graph هر صفحه + داده ساختاریافته (JSON-LD)."""
import json

from django.conf import settings

from .models import PageSEO
from .utils.persian import tel_href

# عنوان و توضیحات پیش‌فرض صفحات؛ مدیر سایت می‌تواند از «سئوی صفحات» آن‌ها را تغییر دهد.
PAGE_DEFAULTS = {
    "home": (
        "سازگار صنعت کاسپین | خدمات دریایی و بندری در بندرعباس",
        "سازگار صنعت کاسپین (SSC) از سال ۱۳۹۳ در بندرعباس؛ تعمیرات و شست‌وشوی انواع کانتینر "
        "و سرویس ایاب‌وذهاب پرسنل شرکت‌ها در اسکله شهید رجایی و مناطق ویژه اقتصادی.",
    ),
    "about": (
        "درباره ما",
        "آشنایی با شرکت سازگار صنعت کاسپین: سال تأسیس، دفتر مرکزی در بندرعباس، زمینهٔ فعالیت، "
        "مزیت‌های رقابتی و چشم‌انداز توسعه.",
    ),
    "services": (
        "خدمات تعمیر و شست‌وشوی کانتینر",
        "تعمیرات و شست‌وشوی کانتینر خشک (DC)، یخچالی (RF)، Open Top و Flat Rack و سرویس "
        "ایاب‌وذهاب پرسنل شرکت‌ها در بندرعباس.",
    ),
    "projects": (
        "پروژه‌ها و سوابق کاری",
        "سوابق همکاری سازگار صنعت کاسپین با شرکت‌های فعال در حوزه خدمات دریایی و بندری و شرکت‌های کشتیرانی.",
    ),
    "partners": (
        "مشتریان و همکاران",
        "مجموعه‌ها و شرکت‌هایی که سازگار صنعت کاسپین با آن‌ها همکاری داشته است.",
    ),
    "certificates": (
        "گواهینامه‌ها و استانداردها",
        "گواهینامه‌ها و استانداردهای قابل انتشار شرکت سازگار صنعت کاسپین.",
    ),
    "contact": (
        "تماس با ما",
        "راه‌های تماس با سازگار صنعت کاسپین در بندرعباس: نشانی، تلفن، موبایل، ایمیل و فرم ارسال پیام.",
    ),
}


def shorten(text, limit=160):
    """متن را برای meta description کوتاه می‌کند (فاصله‌های اضافه حذف و در مرز کلمه بریده می‌شود)."""
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip("،,؛;:.-– ")
    return (cut or text[:limit]) + "…"


def absolute_url(url):
    """نشانی نسبی را با SITE_URL کامل می‌کند."""
    if not url:
        return ""
    if url.startswith(("http://", "https://")):
        return url
    return settings.SITE_URL + url


def build_seo(request, page_key, site, obj=None, title=None, description=None, image_url=None):
    """دیکشنری seo شامل title، description، image و url (canonical) را می‌سازد.

    اولویت: تنظیم اختصاصی همان محتوا (obj) ← سئوی صفحه (PageSEO) ← مقدار پیش‌فرض.
    """
    page_seo = PageSEO.objects.filter(page=page_key).first() if page_key else None
    default_title, default_description = PAGE_DEFAULTS.get(page_key, ("", ""))

    meta_title = (getattr(obj, "meta_title", "") if obj is not None else "") or (
        page_seo.meta_title if page_seo else ""
    )
    if meta_title:
        final_title = meta_title
    else:
        base = title or default_title or site.name_fa
        final_title = base if page_key == "home" or base == site.name_fa else "%s | %s" % (base, site.name_fa)

    final_description = (
        (getattr(obj, "meta_description", "") if obj is not None else "")
        or (page_seo.meta_description if page_seo else "")
        or shorten(description, 160)
        or default_description
        or site.default_meta_description
    )

    image = image_url or ""
    if not image and page_seo and page_seo.og_image:
        image = page_seo.og_image.url
    if not image:
        image = site.og_image_url

    return {
        "title": final_title,
        "description": final_description,
        "image": absolute_url(image),
        "url": settings.SITE_URL + request.path,
    }


def organization_json_ld(site):
    """داده ساختاریافتهٔ Organization؛ فقط با اطلاعات ثبت‌شدهٔ تنظیمات سایت."""
    address = {
        "@type": "PostalAddress",
        "streetAddress": site.address,
        "addressLocality": site.headquarters,
        "postalCode": site.postal_code,
        "addressCountry": "IR",
    }
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": site.name_fa,
        "alternateName": [name for name in (site.name_en, site.short_name) if name],
        "url": settings.SITE_URL + "/",
        "logo": absolute_url(site.logo_url),
        "email": site.email,
        "telephone": tel_href(site.phone),
        "address": {key: value for key, value in address.items() if value},
    }
    data = {key: value for key, value in data.items() if value}
    text = json.dumps(data, ensure_ascii=False)
    # جلوگیری از بسته‌شدن زودهنگام تگ <script>
    return text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
