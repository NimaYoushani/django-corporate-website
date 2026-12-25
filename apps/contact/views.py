import hashlib
import logging
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache

from apps.core.helpers import get_site_settings
from apps.core.seo import build_seo

from .forms import ContactForm, make_form_token
from .models import ContactMessage

logger = logging.getLogger(__name__)

RATE_LIMIT = 5  # حداکثر پیام موفق از هر آی‌پی در بازهٔ زیر
RATE_WINDOW_SECONDS = 60 * 60
DUPLICATE_WINDOW_MINUTES = 15


def _rate_key(request):
    ip = request.META.get("REMOTE_ADDR", "") or "unknown"
    return "contact-rate-" + hashlib.sha256(ip.encode("utf-8")).hexdigest()[:32]


def _is_rate_limited(request):
    try:
        return (cache.get(_rate_key(request)) or 0) >= RATE_LIMIT
    except Exception:  # اگر کش در دسترس نبود، فرم همچنان کار کند
        logger.warning("Contact form rate-limit cache unavailable", exc_info=True)
        return False


def _register_submission(request):
    key = _rate_key(request)
    try:
        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, 1, RATE_WINDOW_SECONDS)
    except Exception:
        logger.warning("Contact form rate-limit cache unavailable", exc_info=True)


def _is_duplicate(data):
    since = timezone.now() - timedelta(minutes=DUPLICATE_WINDOW_MINUTES)
    return ContactMessage.objects.filter(
        created_at__gte=since, phone=data["phone"], subject=data["subject"], message=data["message"]
    ).exists()


def _notify_admin(site, msg):
    """اعلان ایمیلی؛ فقط وقتی SMTP تنظیم شده باشد. خطای ایمیل هرگز ثبت پیام را خراب نمی‌کند."""
    if not settings.CONTACT_EMAIL_ENABLED:
        return
    recipient = settings.CONTACT_NOTIFY_EMAIL or site.contact_notify_email or site.email
    if not recipient:
        return
    body = "\n".join(
        [
            "پیام جدید از فرم تماس وب‌سایت:",
            "",
            "نام: %s" % msg.name,
            "شرکت: %s" % (msg.company or "-"),
            "تلفن: %s" % msg.phone,
            "ایمیل: %s" % (msg.email or "-"),
            "موضوع: %s" % msg.subject,
            "",
            msg.message,
            "",
            "این پیام در پنل مدیریت هم ذخیره شده است.",
        ]
    )
    try:
        EmailMessage(
            subject="پیام جدید از وب‌سایت: %s" % msg.subject[:120],
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient],
            reply_to=[msg.email] if msg.email else None,
        ).send(fail_silently=False)
    except Exception:
        logger.exception("Could not send contact notification email")


@never_cache
def contact(request):
    site = get_site_settings(request)
    sent_url = "%s?sent=1#contact-form" % reverse("contact:contact")

    if request.method == "POST":
        if not site.contact_form_enabled:
            return redirect("contact:contact")
        form = ContactForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            if data.get("website"):
                # فیلد تله پر شده (ربات): بدون ذخیره، مثل موفقیت پاسخ می‌دهیم.
                return redirect(sent_url)
            if _is_rate_limited(request):
                form.add_error(
                    None,
                    "تعداد پیام‌های ارسالی از این دستگاه در یک ساعت گذشته زیاد بوده است. "
                    "لطفاً کمی بعد دوباره تلاش کنید یا تماس تلفنی بگیرید.",
                )
            else:
                if not _is_duplicate(data):
                    msg = ContactMessage.objects.create(
                        name=data["name"],
                        company=data["company"],
                        phone=data["phone"],
                        email=data.get("email", ""),
                        subject=data["subject"],
                        message=data["message"],
                    )
                    _notify_admin(site, msg)
                _register_submission(request)
                return redirect(sent_url)
    else:
        form = ContactForm()

    context = {
        "seo": build_seo(request, "contact", site),
        "form": form,
        "form_token": make_form_token(),
        "sent": request.GET.get("sent") == "1",
    }
    return render(request, "contact/contact.html", context)
