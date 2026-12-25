"""بهینه‌سازی تصاویر بارگذاری‌شده با Pillow (بدون وابستگی به Django).

- تصاویر بزرگ‌تر از max_side کوچک می‌شوند؛
- JPEG/PNG/WebP با فرمت خودشان بازنویسی می‌شوند (حجم کمتر)؛
- متادیتای EXIF (مثل موقعیت GPS گوشی) حذف می‌شود.
"""
from io import BytesIO

SUPPORTED_FORMATS = ("JPEG", "PNG", "WEBP")


def optimize_image_bytes(raw, max_side=2000, quality=85):
    """بایت‌های تصویر بهینه‌شده را به‌صورت (bytes, format) برمی‌گرداند؛ اگر تغییری لازم نباشد None."""
    try:
        from PIL import Image, ImageOps
    except ImportError:  # Pillow نصب نیست؛ فایل بدون تغییر ذخیره می‌شود
        return None

    try:
        img = Image.open(BytesIO(raw))
        fmt = (img.format or "").upper()
        if fmt not in SUPPORTED_FORMATS:
            return None
        has_exif = bool(img.getexif()) if fmt == "JPEG" else False
        img.load()
    except Exception:
        return None

    resized = False
    if fmt == "JPEG":
        img = ImageOps.exif_transpose(img)
    if max(img.size) > max_side:
        img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        resized = True

    out = BytesIO()
    if fmt == "JPEG":
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        img.save(out, "JPEG", quality=quality, optimize=True, progressive=True)
    elif fmt == "PNG":
        img.save(out, "PNG", optimize=True)
    else:
        img.save(out, "WEBP", quality=quality, method=4)

    data = out.getvalue()
    if not resized and not has_exif and len(data) >= len(raw):
        return None
    return data, fmt
