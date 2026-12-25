"""راه‌اندازی خودکار سایت روی هاستی که ترمینال ندارد (دکمهٔ «Execute python script» در cPanel).

مراحل: ساخت جدول‌های پایگاه داده ← جمع‌آوری فایل‌های static ← بارگذاری داده‌های اولیه ←
ساخت کاربر مدیر (اگر متغیرهای DJANGO_SUPERUSER_* در فایل .env تنظیم شده باشند).

اجرای چندباره‌اش بی‌خطر است (داده‌های اولیه فقط وقتی بارگذاری می‌شوند که سایت هنوز خدمت/مشتری/پروژه‌ای ندارد).
بعد از اولین اجرای موفق، رمز مدیر را از فایل .env پاک کنید.
نمونهٔ استفاده در ترمینال:  python setup_site.py
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


def main():
    import django
    from django.core.management import call_command

    django.setup()

    print("1) ساخت/به‌روزرسانی جدول‌های پایگاه داده ...")
    call_command("migrate", interactive=False, verbosity=1)

    print("2) جمع‌آوری فایل‌های static ...")
    call_command("collectstatic", interactive=False, verbosity=0)

    from apps.partners.models import Partner
    from apps.projects.models import Project
    from apps.services.models import Service

    if Service.objects.exists() or Partner.objects.exists() or Project.objects.exists():
        # برای اینکه آنچه مدیر حذف کرده یا ویرایش کرده، با اجرای دوبارهٔ این اسکریپت برنگردد
        print("3) داده‌های سایت از قبل وجود دارند؛ بارگذاری داده‌های اولیه انجام نشد.")
    else:
        print("3) بارگذاری داده‌های اولیهٔ سایت ...")
        call_command("seed_initial_data")

    username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
    password = os.environ.get("DJANGO_SUPERUSER_PASSWORD", "")
    email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()
    if username and password:
        from django.contrib.auth import get_user_model

        user_model = get_user_model()
        if user_model.objects.filter(username=username).exists():
            print("4) کاربر مدیر «%s» از قبل وجود دارد؛ تغییری داده نشد." % username)
        else:
            user_model.objects.create_superuser(username=username, email=email, password=password)
            print("4) کاربر مدیر «%s» ساخته شد. اکنون DJANGO_SUPERUSER_PASSWORD را از فایل .env پاک کنید." % username)
    else:
        print("4) کاربر مدیر ساخته نشد (DJANGO_SUPERUSER_USERNAME و DJANGO_SUPERUSER_PASSWORD در .env تنظیم نشده‌اند).")

    print("تمام شد. اکنون در cPanel دکمهٔ Restart برنامه را بزنید.")


if __name__ == "__main__":
    main()
