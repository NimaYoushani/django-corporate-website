"""توابع کمکی متن فارسی؛ بدون وابستگی به Django تا جداگانه قابل آزمون باشند."""
import re

_PERSIAN = "۰۱۲۳۴۵۶۷۸۹"
_ARABIC = "٠١٢٣٤٥٦٧٨٩"
_TO_PERSIAN = str.maketrans("0123456789", _PERSIAN)
_TO_ASCII = str.maketrans(_PERSIAN + _ARABIC, "0123456789" * 2)

# دنبالهٔ حروف لاتین (مثل DC یا Open Top) که باید در متن راست‌به‌چپ جدا و چپ‌به‌راست نمایش داده شود
_LATIN_RUN = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:[ ][A-Za-z0-9]+)*")
_BRACKETS = re.compile(r"\[(.+?)\]")


def to_persian_digits(value):
    """ارقام لاتین را به ارقام فارسی تبدیل می‌کند."""
    return str(value).translate(_TO_PERSIAN)


def to_ascii_digits(value):
    """ارقام فارسی و عربی را به ارقام لاتین تبدیل می‌کند."""
    return str(value).translate(_TO_ASCII)


def normalize_phone(value):
    """شماره را به ارقام لاتین و بدون فاصله/خط تیره/پرانتز برمی‌گرداند (علامت + اول شماره حفظ می‌شود)."""
    text = to_ascii_digits(value or "").strip()
    plus = text.startswith("+")
    digits = re.sub(r"\D", "", text)
    return ("+" if plus else "") + digits


def tel_href(value):
    """مقدار href برای لینک tel: به قالب بین‌المللی (مثلاً +989302702239)."""
    number = normalize_phone(value)
    if not number:
        return ""
    if number.startswith("+"):
        return number
    if number.startswith("00"):
        return "+" + number[2:]
    if number.startswith("0"):
        return "+98" + number[1:]
    if number.startswith("98") and len(number) >= 11:
        return "+" + number
    if len(number) == 10 and number.startswith("9"):
        return "+98" + number
    return number


def phone_pretty(value):
    """نمایش خوانا با ارقام فارسی: ۰۹۳۰ ۲۷۰ ۲۲۳۹ و ۰۷۶ ۳۳۶۸ ۶۵۶۲."""
    number = normalize_phone(value)
    if re.fullmatch(r"09\d{9}", number):
        groups = (number[:4], number[4:7], number[7:])
    elif re.fullmatch(r"0\d{10}", number):
        groups = (number[:3], number[3:7], number[7:])
    else:
        return to_persian_digits((value or "").strip())
    return to_persian_digits(" ".join(groups))


def split_lines(text):
    """متن چندخطی را به فهرست خط‌های غیرخالی تبدیل می‌کند."""
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def latin_isolate_html(text, escape):
    """متن را escape می‌کند و هر دنبالهٔ لاتین را داخل <bdi class="lat"> می‌گذارد."""
    text = text or ""
    out = []
    pos = 0
    for match in _LATIN_RUN.finditer(text):
        out.append(escape(text[pos:match.start()]))
        out.append('<bdi class="lat">%s</bdi>' % escape(match.group(0)))
        pos = match.end()
    out.append(escape(text[pos:]))
    return "".join(out)


def paragraphs_html(text, escape):
    """هر خط متن را به یک <p> تبدیل می‌کند (با escape کامل)."""
    return "".join("<p>%s</p>" % escape(line) for line in split_lines(text))


def emphasis_brackets_html(text, escape):
    """عبارت داخل [ ] را داخل <em> می‌گذارد؛ بقیهٔ متن escape می‌شود."""
    escaped = escape(text or "")
    return _BRACKETS.sub(r"<em>\1</em>", escaped)
