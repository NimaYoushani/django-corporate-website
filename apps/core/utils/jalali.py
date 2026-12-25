"""تبدیل تاریخ میلادی به شمسی (الگوریتم عددی؛ بدون وابستگی خارجی)."""
import datetime

_G_D_M = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)

JALALI_MONTHS = (
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
)


def gregorian_to_jalali(gy, gm, gd):
    """(سال، ماه، روز) میلادی را به (سال، ماه، روز) شمسی تبدیل می‌کند."""
    if gy > 1600:
        jy = 979
        gy -= 1600
    else:
        jy = 0
        gy -= 621
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        (365 * gy)
        + ((gy2 + 3) // 4)
        - ((gy2 + 99) // 100)
        + ((gy2 + 399) // 400)
        - 80
        + gd
        + _G_D_M[gm - 1]
    )
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30
    return jy, jm, jd


def to_jalali(value):
    """date یا datetime را به (سال، ماه، روز) شمسی تبدیل می‌کند."""
    return gregorian_to_jalali(value.year, value.month, value.day)


def jalali_year_now():
    return to_jalali(datetime.date.today())[0]


def format_jalali(value, with_time=False):
    """مثلاً «۱۴۰۵/۰۹/۰۹» یا «۱۴۰۵/۰۹/۰۹ ۱۱:۴۷» با ارقام فارسی."""
    from .persian import to_persian_digits

    jy, jm, jd = to_jalali(value)
    text = "%04d/%02d/%02d" % (jy, jm, jd)
    if with_time and hasattr(value, "hour"):
        text += " %02d:%02d" % (value.hour, value.minute)
    return to_persian_digits(text)
