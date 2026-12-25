#!/usr/bin/env python
"""ابزار خط فرمان Django."""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django نصب نیست. ابتدا محیط مجازی را فعال کنید و دستور "
            "pip install -r requirements.txt را اجرا کنید."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
