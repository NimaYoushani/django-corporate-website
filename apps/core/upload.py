import os
import uuid

from django.utils.deconstruct import deconstructible


@deconstructible
class UploadTo:
    """مسیر ذخیرهٔ فایل: <پوشه>/<نام تصادفی><پسوند>.

    نام اصلی فایل (که ممکن است فارسی، تکراری یا حاوی اطلاعات اضافه باشد) نگه داشته نمی‌شود.
    """

    def __init__(self, folder):
        self.folder = folder

    def __call__(self, instance, filename):
        ext = os.path.splitext(filename)[1].lower()
        return "%s/%s%s" % (self.folder, uuid.uuid4().hex[:16], ext)
