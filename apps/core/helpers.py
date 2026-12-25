import logging

from .models import SiteSettings

logger = logging.getLogger(__name__)


def get_site_settings(request):
    """تنظیمات سایت را برای هر درخواست فقط یک‌بار از پایگاه داده می‌خواند."""
    cached = getattr(request, "_ssc_site_settings", None)
    if cached is None:
        try:
            cached = SiteSettings.load()
        except Exception:
            # مثلاً پیش از اجرای migrate؛ سایت با مقادیر پیش‌فرض بالا می‌آید و خطا ثبت می‌شود.
            logger.exception("Could not load SiteSettings")
            cached = SiteSettings()
        request._ssc_site_settings = cached
    return cached
