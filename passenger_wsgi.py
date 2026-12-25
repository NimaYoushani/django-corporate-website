"""نقطهٔ ورود WSGI برای cPanel (Setup Python App / Phusion Passenger).

در تنظیمات Python App مقدار «Application startup file» را passenger_wsgi.py و
«Application Entry point» را application قرار دهید.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from config.wsgi import application  # noqa: E402,F401
