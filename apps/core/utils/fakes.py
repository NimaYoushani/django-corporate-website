"""ابزارهای مشترک آزمون‌ها (تصویر و PDF نمونه، پوشهٔ موقت media).

فقط آزمون‌ها این ماژول را import می‌کنند؛ اجرای عادی سایت به آن نیاز ندارد.
"""
import io
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

# یک PDF بسیار کوچک ولی با سرآیند درست (برای اعتبارسنجی «PDF واقعی»)
PDF_BYTES = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"


class TempMediaMixin:
    """فایل‌های بارگذاری‌شدهٔ آزمون در یک پوشهٔ موقت ذخیره می‌شوند، نه در media واقعی سایت."""

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix="ssc-test-media-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)


def png_bytes(size=(64, 48), color=(30, 90, 160)):
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, "PNG")
    return buffer.getvalue()


def png_upload(name="photo.png", size=(64, 48), color=(30, 90, 160)):
    """فایل PNG واقعی به‌شکل یک بارگذاری تازه (مثل آنچه از پنل مدیریت می‌رسد)."""
    return SimpleUploadedFile(name, png_bytes(size, color), content_type="image/png")


def pdf_upload(name="certificate.pdf", content=PDF_BYTES):
    return SimpleUploadedFile(name, content, content_type="application/pdf")
