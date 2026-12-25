"""پشتیبان‌گیری کامل از سایت: دادهٔ پایگاه داده (JSON) + فایل‌های بارگذاری‌شده (media) در یک ZIP.

نمونه:
    python manage.py backup_site
    python manage.py backup_site --output-dir /home/USER/backups --keep 10
"""
import io
import zipfile
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

README = """پشتیبان وب‌سایت سازگار صنعت کاسپین
=================================
data.json  : همهٔ محتوای سایت و کاربران پنل مدیریت (خروجی dumpdata)
media/     : تصاویر و فایل‌های بارگذاری‌شده از پنل مدیریت

بازیابی: python manage.py restore_site <این-فایل.zip>
(راهنمای کامل در docs/03-backup-restore.fa.md)
"""

EXCLUDED = ["contenttypes", "auth.permission", "sessions", "admin.logentry"]


class Command(BaseCommand):
    help = "از دادهٔ سایت و فایل‌های media یک فایل ZIP پشتیبان می‌سازد."

    def add_arguments(self, parser):
        parser.add_argument(
            "--output-dir",
            default=None,
            help="پوشهٔ ذخیرهٔ پشتیبان (پیش‌فرض: پوشهٔ backups کنار manage.py). بهتر است خارج از public_html باشد.",
        )
        parser.add_argument(
            "--keep",
            type=int,
            default=0,
            help="فقط این تعداد پشتیبان اخیر نگه داشته شود و قدیمی‌ترها حذف شوند (۰ = هیچ‌کدام حذف نشود).",
        )

    def handle(self, *args, **options):
        out_dir = Path(options["output_dir"]) if options["output_dir"] else Path(settings.BASE_DIR) / "backups"
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = timezone.localtime().strftime("%Y%m%d-%H%M%S")
        target = out_dir / ("ssc-backup-%s.zip" % stamp)

        buffer = io.StringIO()
        call_command(
            "dumpdata",
            exclude=EXCLUDED,
            natural_foreign=True,
            natural_primary=True,
            indent=2,
            stdout=buffer,
        )

        media_root = Path(settings.MEDIA_ROOT)
        files = 0
        with zipfile.ZipFile(str(target), "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("README.txt", README)
            archive.writestr("data.json", buffer.getvalue())
            if media_root.is_dir():
                for path in sorted(media_root.rglob("*")):
                    if path.is_file():
                        archive.write(str(path), "media/" + path.relative_to(media_root).as_posix())
                        files += 1

        self.stdout.write(self.style.SUCCESS("پشتیبان ساخته شد: %s (%d فایل media)" % (target, files)))

        keep = options["keep"]
        if keep and keep > 0:
            old = sorted(out_dir.glob("ssc-backup-*.zip"))[:-keep]
            for path in old:
                path.unlink()
                self.stdout.write("حذف پشتیبان قدیمی: %s" % path.name)
