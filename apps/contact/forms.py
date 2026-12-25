import re
import time

from django import forms
from django.core import signing

from apps.core.utils.persian import normalize_phone

TOKEN_SALT = "ssc.contact.form"
MIN_FILL_SECONDS = 2  # ارسال سریع‌تر از این معمولاً ربات است
MAX_FORM_AGE_SECONDS = 2 * 60 * 60

_PHONE_RE = re.compile(r"^\+?\d{8,15}$")
_URL_RE = re.compile(r"https?://|www\.", re.IGNORECASE)


def make_form_token():
    """توکن امضاشدهٔ زمان نمایش فرم (برای تشخیص ارسال خودکار و فرم‌های بسیار قدیمی)."""
    return signing.TimestampSigner(salt=TOKEN_SALT).sign(str(int(time.time())))


def check_form_token(token):
    """None اگر توکن درست باشد؛ وگرنه یکی از 'expired'، 'invalid'، 'too_fast'."""
    try:
        value = signing.TimestampSigner(salt=TOKEN_SALT).unsign(token or "", max_age=MAX_FORM_AGE_SECONDS)
        issued_at = int(value)
    except signing.SignatureExpired:
        return "expired"
    except (signing.BadSignature, ValueError):
        return "invalid"
    if time.time() - issued_at < MIN_FILL_SECONDS:
        return "too_fast"
    return None


def _collapse(value):
    return re.sub(r"\s+", " ", value or "").strip()


class ContactForm(forms.Form):
    """اعتبارسنجی سمت سرور فرم تماس؛ فیلدها در قالب به‌صورت دستی (مطابق طراحی) رندر می‌شوند."""

    name = forms.CharField(
        label="نام و نام خانوادگی",
        max_length=120,
        error_messages={
            "required": "نام و نام خانوادگی را وارد کنید.",
            "max_length": "نام بیش از حد طولانی است.",
        },
    )
    company = forms.CharField(
        label="نام شرکت",
        max_length=150,
        required=False,
        error_messages={"max_length": "نام شرکت بیش از حد طولانی است."},
    )
    phone = forms.CharField(
        label="شماره تماس",
        max_length=30,
        error_messages={
            "required": "شماره تماس را وارد کنید.",
            "max_length": "شماره تماس معتبر نیست.",
        },
    )
    email = forms.EmailField(
        label="ایمیل",
        max_length=254,
        required=False,
        error_messages={"invalid": "نشانی ایمیل معتبر نیست."},
    )
    subject = forms.CharField(
        label="موضوع",
        max_length=200,
        error_messages={
            "required": "موضوع پیام را وارد کنید.",
            "max_length": "موضوع بیش از حد طولانی است.",
        },
    )
    message = forms.CharField(
        label="متن پیام",
        min_length=10,
        max_length=3000,
        error_messages={
            "required": "متن پیام را بنویسید.",
            "min_length": "متن پیام خیلی کوتاه است؛ لطفاً حداقل ۱۰ نویسه بنویسید.",
            "max_length": "متن پیام بیش از ۳۰۰۰ نویسه است.",
        },
    )
    # تله برای ربات‌ها: برای کاربر واقعی نامرئی است و باید خالی بماند.
    website = forms.CharField(required=False)
    form_token = forms.CharField(required=False)

    def clean_name(self):
        return _collapse(self.cleaned_data["name"])

    def clean_company(self):
        return _collapse(self.cleaned_data.get("company", ""))

    def clean_subject(self):
        return _collapse(self.cleaned_data["subject"])

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data["phone"])
        if not _PHONE_RE.match(phone):
            raise forms.ValidationError("شماره تماس معتبر وارد کنید؛ مثلاً ۰۹۱۲۱۲۳۴۵۶۷.")
        return phone

    def clean_message(self):
        message = (self.cleaned_data["message"] or "").strip()
        if len(_URL_RE.findall(message)) > 2:
            raise forms.ValidationError("لطفاً در پیام بیش از دو لینک قرار ندهید.")
        return message

    def clean(self):
        cleaned = super().clean()
        problem = check_form_token(cleaned.get("form_token", ""))
        if problem in ("expired", "invalid"):
            raise forms.ValidationError("مهلت این فرم تمام شده است؛ لطفاً دوباره دکمهٔ ارسال را بزنید.")
        if problem == "too_fast":
            raise forms.ValidationError("ارسال بسیار سریع بود؛ لطفاً چند ثانیه بعد دوباره تلاش کنید.")
        return cleaned
