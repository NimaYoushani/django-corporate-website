from django import template
from django.utils import timezone
from django.utils.html import conditional_escape, escape
from django.utils.safestring import mark_safe

from apps.core.icons import ICONS
from apps.core.utils import jalali, persian

register = template.Library()


@register.simple_tag
def icon(name, css=""):
    """آیکن SVG سایت را با همان نشانه‌گذاری طراحی رندر می‌کند: {% icon "wrench" %}."""
    inner = ICONS.get(name)
    if inner is None:
        return ""
    extra = (" " + escape(css)) if css else ""
    return mark_safe(
        '<svg class="ic i-%s%s" viewBox="0 0 24 24" aria-hidden="true" focusable="false">%s</svg>'
        % (name, extra, inner)
    )


@register.filter
def persian_digits(value):
    """ارقام لاتین را فارسی می‌کند."""
    if value is None or value == "":
        return ""
    return persian.to_persian_digits(value)


@register.filter
def phone_pretty(value):
    return persian.phone_pretty(value)


@register.filter
def tel_href(value):
    return persian.tel_href(value)


@register.filter(needs_autoescape=True)
def latin(value, autoescape=True):
    """هر دنبالهٔ حروف لاتین (DC، Open Top، ...) را داخل <bdi class="lat"> می‌گذارد."""
    esc = conditional_escape if autoescape else str
    return mark_safe(persian.latin_isolate_html(str(value or ""), esc))


@register.filter(needs_autoescape=True)
def paragraphs(value, autoescape=True):
    """هر خط متن را به یک <p> تبدیل می‌کند."""
    esc = conditional_escape if autoescape else str
    return mark_safe(persian.paragraphs_html(str(value or ""), esc))


@register.filter(needs_autoescape=True)
def emphasize(value, autoescape=True):
    """متن داخل [ ] را با تگ <em> برجسته می‌کند."""
    esc = conditional_escape if autoescape else str
    return mark_safe(persian.emphasis_brackets_html(str(value or ""), esc))


@register.filter
def split_lines(value):
    return persian.split_lines(value)


@register.filter
def jdate(value, arg=""):
    """تاریخ شمسی با ارقام فارسی؛ {{ obj.created_at|jdate:"time" }} برای نمایش ساعت."""
    if not value:
        return ""
    if hasattr(value, "tzinfo") and timezone.is_aware(value):
        value = timezone.localtime(value)
    return jalali.format_jalali(value, with_time=(arg == "time"))
