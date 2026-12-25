"""خواندن فایل .env ساده (KEY=VALUE) بدون وابستگی خارجی.

متغیرهایی که از قبل در محیط تعریف شده‌اند (مثلاً در بخش Environment variables
پنل cPanel) اولویت دارند و با مقدار فایل جایگزین نمی‌شوند.
"""
import os


def load_env_file(path, environ=None):
    environ = os.environ if environ is None else environ
    try:
        handle = open(path, encoding="utf-8")
    except OSError:
        return False
    with handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[len("export "):]
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            elif " #" in value:
                value = value.split(" #", 1)[0].rstrip()
            if key:
                environ.setdefault(key, value)
    return True
