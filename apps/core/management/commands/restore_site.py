"""بازیابی پشتیبانی که با backup_site ساخته شده است.

نمونه (روی دیتابیس تازهٔ migrate‌شده):
    python manage.py restore_site /home/USER/backups/ssc-backup-20260101-120000.zip

هشدار: رکوردهای هم‌شناسه با محتوای پشتیبان جایگزین می‌شوند.
"""
import shutil
import tempfile
import zipfile
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "دادهٔ سایت و فایل‌های media را از یک ZIP پشتیبان بازیابی می‌کند."

    def add_arguments(self, parser):
        parser.add_argument("backup", help="مسیر فایل ZIP پشتیبان")
        parser.add_argument("--skip-media", action="store_true", help="فقط دادهٔ پایگاه داده بازیابی شود.")

    def handle(self, *args, **options):
        backup = Path(options["backup"])
        if not backup.is_file() or not zipfile.is_zipfile(str(backup)):
            raise CommandError("فایل ZIP پشتیبان پیدا نشد یا معتبر نیست: %s" % backup)

        media_root = Path(settings.MEDIA_ROOT).resolve()
        with zipfile.ZipFile(str(backup)) as archive:
            names = archive.namelist()
            if "data.json" not in names:
                raise CommandError("این ZIP فایل data.json ندارد؛ پشتیبان معتبر نیست.")

            workdir = Path(tempfile.mkdtemp(prefix="ssc-restore-"))
            try:
                data_file = workdir / "data.json"
                data_file.write_bytes(archive.read("data.json"))
                call_command("loaddata", str(data_file), verbosity=1, stdout=self.stdout)
                self.stdout.write("دادهٔ پایگاه داده بازیابی شد.")

                if not options["skip_media"]:
                    restored = 0
                    for name in names:
                        if not name.startswith("media/") or name.endswith("/"):
                            continue
                        relative = Path(name[len("media/"):])
                        destination = (media_root / relative).resolve()
                        # جلوگیری از نوشتن بیرون از پوشهٔ media (مثلاً با نام‌های حاوی ..)
                        if media_root not in destination.parents:
                            self.stderr.write("نام نامعتبر نادیده گرفته شد: %s" % name)
                            continue
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        with archive.open(name) as source, open(str(destination), "wb") as target:
                            shutil.copyfileobj(source, target)
                        restored += 1
                    self.stdout.write("%d فایل media بازیابی شد." % restored)
            finally:
                shutil.rmtree(str(workdir), ignore_errors=True)

        self.stdout.write(self.style.SUCCESS("بازیابی کامل شد. سایت را (Restart) کنید."))
