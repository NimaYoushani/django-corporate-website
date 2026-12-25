"""اعتبارسنجی فایل‌های بارگذاری‌شده از پنل مدیریت."""
import os

from django.core.exceptions import ValidationError

MAX_IMAGE_BYTES = 12 * 1024 * 1024
MAX_PDF_BYTES = 10 * 1024 * 1024
IMAGE_EXTENSIONS = ("jpg", "jpeg", "png", "webp")


def _extension(value):
    return os.path.splitext(getattr(value, "name", "") or "")[1].lower().lstrip(".")


def _is_new_upload(value):
    # فایل‌های قبلاً ذخیره‌شده دوباره بررسی نمی‌شوند (از خواندن دیسک جلوگیری می‌شود).
    return not getattr(value, "_committed", True)


def validate_image_file(value):
    """فقط JPG، PNG و WebP تا حداکثر ۱۲ مگابایت (تصویر بعد از ذخیره بهینه و کوچک می‌شود)."""
    if _extension(value) not in IMAGE_EXTENSIONS:
        raise ValidationError("فقط تصاویر با پسوند JPG، PNG یا WebP پذیرفته می‌شود.")
    if _is_new_upload(value) and value.size > MAX_IMAGE_BYTES:
        raise ValidationError("حجم تصویر نباید بیشتر از ۱۲ مگابایت باشد.")


def validate_pdf_file(value):
    """فقط PDF واقعی تا حداکثر ۱۰ مگابایت."""
    if _extension(value) != "pdf":
        raise ValidationError("فقط فایل PDF پذیرفته می‌شود.")
    if not _is_new_upload(value):
        return
    if value.size > MAX_PDF_BYTES:
        raise ValidationError("حجم فایل PDF نباید بیشتر از ۱۰ مگابایت باشد.")
    handle = value.file
    try:
        handle.seek(0)
        header = handle.read(5)
        handle.seek(0)
    except Exception:
        raise ValidationError("خواندن فایل ممکن نشد.")
    if header != b"%PDF-":
        raise ValidationError("این فایل یک PDF معتبر نیست.")


def validate_https_url(value):
    if value and not value.lower().startswith("https://"):
        raise ValidationError("نشانی باید با https:// شروع شود.")
