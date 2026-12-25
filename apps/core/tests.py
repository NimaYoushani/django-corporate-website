"""آزمون‌های خودکار هستهٔ سایت: ابزارهای متنی و تاریخ، اعتبارسنجی فایل، سئو، صفحات عمومی،
robots/sitemap، پنل مدیریت، داده‌های اولیه و پشتیبان‌گیری.

اجرا:   python manage.py test
(روی دستگاه خودتان بدون فایل .env:  DJANGO_DEBUG=1 python manage.py test)
"""
import datetime
import io
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from apps.certificates.models import Certificate
from apps.contact.models import ContactMessage
from apps.core import validators
from apps.core.defaults import DEFAULT_HERO_ALT, DEFAULT_NAME_FA
from apps.core.helpers import get_site_settings
from apps.core.management.commands import seed_initial_data as seed
from apps.core.models import Advantage, PageSEO, SiteSettings, VisionItem
from apps.core.seo import PAGE_DEFAULTS, shorten
from apps.core.templatetags import ssc_tags
from apps.core.upload import UploadTo
from apps.core.utils import jalali, persian
from apps.core.utils.envfile import load_env_file
from apps.core.utils.fakes import TempMediaMixin
from apps.core.utils.images import optimize_image_bytes
from apps.partners.models import Partner
from apps.projects.models import Project, ProjectCategory
from apps.services.models import Service, ServiceChip, ServiceFeature

# اگر روی هاست آزمون را اجرا می‌کنید و ریدایرکت اجباری HTTPS روشن است، آزمون‌ها نباید به آن بخورند.
NO_SSL = override_settings(SECURE_SSL_REDIRECT=False)

STATIC_PAGES = (
    "core:home",
    "core:about",
    "services:list",
    "projects:list",
    "partners:list",
    "certificates:list",
    "contact:contact",
)


# --------------------------------------------------------------------------------------------
# ابزارهای بدون پایگاه داده
# --------------------------------------------------------------------------------------------
class PersianUtilsTests(SimpleTestCase):
    def test_digit_conversion(self):
        self.assertEqual(persian.to_persian_digits("Tel 0912"), "Tel ۰۹۱۲")
        self.assertEqual(persian.to_ascii_digits("۰۹۱۲٣"), "09123")

    def test_phone_normalisation(self):
        self.assertEqual(persian.normalize_phone("+98 (912) 123-4567"), "+989121234567")
        self.assertEqual(persian.normalize_phone("۰۹۱۲ ۱۲۳ ۴۵۶۷"), "09121234567")
        self.assertEqual(persian.normalize_phone(None), "")

    def test_tel_href_is_international(self):
        cases = {
            "09302702239": "+989302702239",
            "07633686562": "+987633686562",
            "+989302702239": "+989302702239",
            "00989302702239": "+989302702239",
            "9302702239": "+989302702239",
            "989302702239": "+989302702239",
            "": "",
            None: "",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(persian.tel_href(raw), expected)

    def test_phone_pretty(self):
        self.assertEqual(persian.phone_pretty("09302702239"), "۰۹۳۰ ۲۷۰ ۲۲۳۹")
        self.assertEqual(persian.phone_pretty("07633686562"), "۰۷۶ ۳۳۶۸ ۶۵۶۲")
        self.assertEqual(persian.phone_pretty(""), "")

    def test_latin_runs_are_isolated_and_everything_is_escaped(self):
        self.assertEqual(
            persian.latin_isolate_html("کانتینر Open Top و DC", escape),
            'کانتینر <bdi class="lat">Open Top</bdi> و <bdi class="lat">DC</bdi>',
        )
        dangerous = persian.latin_isolate_html("<script>alert(1)</script>", escape)
        self.assertNotIn("<script>", dangerous)
        self.assertIn("&lt;", dangerous)

    def test_paragraphs_and_emphasis_escape_html(self):
        self.assertEqual(persian.paragraphs_html("الف\n\n<b>ب</b>", escape), "<p>الف</p><p>&lt;b&gt;ب&lt;/b&gt;</p>")
        self.assertEqual(
            persian.emphasis_brackets_html("همراه در [مسیر] <توسعه>", escape),
            "همراه در <em>مسیر</em> &lt;توسعه&gt;",
        )
        self.assertEqual(persian.split_lines(" a \n\n b\n"), ["a", "b"])


class JalaliTests(SimpleTestCase):
    def test_known_dates(self):
        cases = {
            (2025, 3, 21): (1404, 1, 1),
            (2025, 3, 20): (1403, 12, 30),  # آخرین روز سال کبیسه
            (2024, 3, 20): (1403, 1, 1),
            (2023, 3, 21): (1402, 1, 1),
            (2026, 3, 20): (1404, 12, 29),
            (2026, 3, 21): (1405, 1, 1),
            (2026, 9, 23): (1405, 7, 1),
            (2026, 12, 1): (1405, 9, 10),
            (1979, 2, 11): (1357, 11, 22),
        }
        for gregorian, expected in cases.items():
            with self.subTest(gregorian=gregorian):
                self.assertEqual(jalali.gregorian_to_jalali(*gregorian), expected)

    def test_formatting(self):
        self.assertEqual(jalali.format_jalali(datetime.date(2026, 12, 1)), "۱۴۰۵/۰۹/۱۰")
        moment = datetime.datetime(2026, 12, 1, 14, 5)
        self.assertEqual(jalali.format_jalali(moment, with_time=True), "۱۴۰۵/۰۹/۱۰ ۱۴:۰۵")


class EnvFileTests(SimpleTestCase):
    def test_parsing_and_precedence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            path.write_text(
                "# comment\n"
                "\n"
                "A=1\n"
                "export B = two words \n"
                'C="quoted # not a comment"\n'
                "D='single'\n"
                "E=value # trailing comment\n"
                "F=\n"
                "no_equals_line\n"
                "KEEP=from-file\n",
                encoding="utf-8",
            )
            environ = {"KEEP": "from-real-environment"}
            self.assertTrue(load_env_file(path, environ))
        self.assertEqual(environ["A"], "1")
        self.assertEqual(environ["B"], "two words")
        self.assertEqual(environ["C"], "quoted # not a comment")
        self.assertEqual(environ["D"], "single")
        self.assertEqual(environ["E"], "value")
        self.assertEqual(environ["F"], "")
        self.assertNotIn("no_equals_line", environ)
        self.assertEqual(environ["KEEP"], "from-real-environment")  # متغیر واقعی محیط اولویت دارد

    def test_missing_file_is_fine(self):
        self.assertFalse(load_env_file("/nonexistent/path/.env", {}))


def _image_bytes(fmt, size, **save_kwargs):
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", size, (30, 90, 160)).save(buffer, fmt, **save_kwargs)
    return buffer.getvalue()


class ImageOptimizeTests(SimpleTestCase):
    def test_large_image_is_downscaled(self):
        from PIL import Image

        data, fmt = optimize_image_bytes(_image_bytes("PNG", (3000, 1500)), max_side=2000)
        self.assertEqual(fmt, "PNG")
        self.assertEqual(Image.open(io.BytesIO(data)).size, (2000, 1000))

    def test_exif_is_stripped_from_jpeg(self):
        from PIL import Image

        exif = Image.Exif()
        exif[0x010F] = "TestCamera"  # Make
        raw = _image_bytes("JPEG", (400, 300), exif=exif)
        self.assertTrue(Image.open(io.BytesIO(raw)).getexif())  # فایل مبدأ EXIF دارد
        data, fmt = optimize_image_bytes(raw)
        self.assertEqual(fmt, "JPEG")
        self.assertFalse(Image.open(io.BytesIO(data)).getexif())

    def test_unsupported_or_broken_data_is_left_alone(self):
        self.assertIsNone(optimize_image_bytes(b"not an image"))
        self.assertIsNone(optimize_image_bytes(_image_bytes("GIF", (20, 20))))

    def test_already_small_image_is_unchanged(self):
        self.assertIsNone(optimize_image_bytes(_image_bytes("PNG", (50, 50), optimize=True)))


class FakeUpload:
    """شبیه FieldFile یک فایل تازه بارگذاری‌شده (هنوز ذخیره‌نشده)."""

    def __init__(self, name, content=b"x", size=None):
        self.name = name
        self.file = io.BytesIO(content)
        self.size = len(content) if size is None else size
        self._committed = False


class FileValidatorTests(SimpleTestCase):
    def test_image_extensions(self):
        for name in ("a.jpg", "a.jpeg", "a.png", "a.webp", "A.PNG"):
            with self.subTest(name=name):
                validators.validate_image_file(FakeUpload(name))
        for name in ("a.gif", "a.svg", "a.exe", "a.php", "a"):
            with self.subTest(name=name):
                with self.assertRaises(ValidationError):
                    validators.validate_image_file(FakeUpload(name))

    def test_image_size_limit(self):
        validators.validate_image_file(FakeUpload("a.jpg", size=validators.MAX_IMAGE_BYTES))
        with self.assertRaises(ValidationError):
            validators.validate_image_file(FakeUpload("a.jpg", size=validators.MAX_IMAGE_BYTES + 1))

    def test_pdf_must_be_a_real_pdf(self):
        validators.validate_pdf_file(FakeUpload("a.pdf", b"%PDF-1.7 ..."))
        with self.assertRaises(ValidationError):
            validators.validate_pdf_file(FakeUpload("a.pdf", b"<html>not a pdf</html>"))
        with self.assertRaises(ValidationError):
            validators.validate_pdf_file(FakeUpload("a.png", b"%PDF-1.7 ..."))
        with self.assertRaises(ValidationError):
            validators.validate_pdf_file(FakeUpload("a.pdf", b"%PDF-1.7", size=validators.MAX_PDF_BYTES + 1))

    def test_https_only_urls(self):
        validators.validate_https_url("https://example.com/embed")
        validators.validate_https_url("")
        with self.assertRaises(ValidationError):
            validators.validate_https_url("http://example.com/embed")

    def test_uploaded_names_are_random_and_keep_only_the_extension(self):
        path = UploadTo("certificates")(None, "عکس من (۱).JPG")
        self.assertRegex(path, r"^certificates/[0-9a-f]{16}\.jpg$")
        self.assertNotEqual(path, UploadTo("certificates")(None, "عکس من (۱).JPG"))


class TemplateTagTests(SimpleTestCase):
    def test_persian_digits(self):
        self.assertEqual(ssc_tags.persian_digits(1405), "۱۴۰۵")
        self.assertEqual(ssc_tags.persian_digits(""), "")
        self.assertEqual(ssc_tags.persian_digits(None), "")

    def test_jdate(self):
        self.assertEqual(ssc_tags.jdate(datetime.date(2026, 12, 1)), "۱۴۰۵/۰۹/۱۰")
        self.assertEqual(ssc_tags.jdate(None), "")
        # ۲۰:۳۰ UTC برابر ۰۰:۰۰ بامداد روز بعد به وقت تهران است
        aware = datetime.datetime(2026, 12, 1, 20, 30, tzinfo=datetime.timezone.utc)
        self.assertEqual(ssc_tags.jdate(aware, "time"), "۱۴۰۵/۰۹/۱۱ ۰۰:۰۰")

    def test_text_filters_escape_user_content(self):
        self.assertIn('<bdi class="lat">DC</bdi>', ssc_tags.latin("کانتینر DC"))
        self.assertNotIn("<script>", ssc_tags.latin("<script>x</script>"))
        self.assertEqual(ssc_tags.paragraphs("الف\nب"), "<p>الف</p><p>ب</p>")
        self.assertEqual(ssc_tags.paragraphs("<script>"), "<p>&lt;script&gt;</p>")
        self.assertEqual(ssc_tags.emphasize("الف [ب] ج"), "الف <em>ب</em> ج")

    def test_icon_tag(self):
        svg = str(ssc_tags.icon("phone"))
        self.assertTrue(svg.startswith('<svg class="ic i-phone"'))
        self.assertIn('aria-hidden="true"', svg)
        self.assertIn("ic i-chevron-left flip", str(ssc_tags.icon("chevron-left", "flip")))
        self.assertEqual(ssc_tags.icon("no-such-icon"), "")


class SeoHelperTests(SimpleTestCase):
    def test_shorten(self):
        self.assertEqual(shorten("  متن   کوتاه "), "متن کوتاه")
        self.assertEqual(shorten(None), "")
        result = shorten("سازگار صنعت کاسپین " * 30, 160)
        self.assertLessEqual(len(result), 161)
        self.assertTrue(result.endswith("…"))
        self.assertNotIn("  ", result)


# --------------------------------------------------------------------------------------------
# صفحات عمومی
# --------------------------------------------------------------------------------------------
@NO_SSL
class SiteSettingsTests(TestCase):
    def test_load_creates_a_single_row_with_defaults_from_the_requirements(self):
        site = SiteSettings.load()
        self.assertEqual(site.pk, 1)
        self.assertEqual(site.name_fa, DEFAULT_NAME_FA)
        self.assertTrue(site.contact_form_enabled)
        self.assertFalse(site.show_registration_number)  # شمارهٔ ثبت فقط با تأیید کارفرما نمایش داده می‌شود

    def test_only_one_row_can_exist(self):
        SiteSettings.load()
        SiteSettings(name_fa="نام دیگر").save()
        self.assertEqual(SiteSettings.objects.count(), 1)
        self.assertEqual(SiteSettings.objects.get().name_fa, "نام دیگر")

    def test_images_fall_back_to_the_designed_defaults(self):
        site = SiteSettings.load()
        self.assertTrue(site.logo_url.endswith("img/logo.png"))
        self.assertTrue(site.hero_image_url.endswith("img/hero.webp"))
        self.assertEqual(site.hero_alt, DEFAULT_HERO_ALT)
        site.hero_image_alt = "متن دلخواه"
        self.assertEqual(site.hero_alt, "متن دلخواه")

    def test_get_site_settings_is_cached_per_request(self):
        request = RequestFactory().get("/")
        self.assertIs(get_site_settings(request), get_site_settings(request))


@NO_SSL
class PublicPagesTests(TestCase):
    def test_every_public_page_renders_with_seo_basics(self):
        for name in STATIC_PAGES:
            with self.subTest(page=name):
                url = reverse(name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                html = response.content.decode("utf-8")
                self.assertIn('<html lang="fa" dir="rtl">', html)
                self.assertRegex(html, r"<title>[^<]+</title>")
                self.assertEqual(len(re.findall(r"<h1[\s>]", html)), 1)
                self.assertIn('<link rel="canonical" href="%s%s">' % (settings.SITE_URL, url), html)
                for marker in ('name="description"', 'property="og:title"', 'property="og:image"', 'name="twitter:card"'):
                    self.assertIn(marker, html)

    def test_home_json_ld_is_valid_and_contains_only_real_values(self):
        html = self.client.get(reverse("core:home")).content.decode("utf-8")
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(data["@type"], "Organization")
        self.assertEqual(data["name"], DEFAULT_NAME_FA)
        self.assertEqual(data["url"], settings.SITE_URL + "/")
        self.assertEqual(data["address"]["addressCountry"], "IR")
        self.assertTrue(all(value for value in data.values()))  # هیچ فیلد خالی یا ساختگی‌ای نیست
        about = self.client.get(reverse("core:about")).content.decode("utf-8")
        self.assertNotIn("application/ld+json", about)

    def test_json_ld_cannot_break_out_of_its_script_tag(self):
        site = SiteSettings.load()
        site.name_fa = "</script><b>x</b>"
        site.save()
        html = self.client.get(reverse("core:home")).content.decode("utf-8")
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIn("\\u003c/script\\u003e", match.group(1))

    def test_nothing_unconfirmed_is_claimed_by_default(self):
        for name in ("core:home", "core:about", "services:list", "certificates:list"):
            with self.subTest(page=name):
                html = self.client.get(reverse(name)).content.decode("utf-8")
                self.assertNotIn("ISO", html)

    def test_certificates_page_is_honest_when_empty(self):
        response = self.client.get(reverse("certificates:list"))
        self.assertContains(response, "پس از تأیید نهایی منتشر می‌شوند")
        self.assertNotContains(response, "data-lightbox")

    def test_unknown_url_gives_a_branded_404(self):
        response = self.client.get("/no-such-page/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "صفحهٔ مورد نظر پیدا نشد", status_code=404)
        self.assertContains(response, "noindex", status_code=404)

    def test_page_seo_overrides_defaults(self):
        PageSEO.objects.create(page="about", meta_title="عنوان آزمایشی", meta_description="توضیح آزمایشی")
        html = self.client.get(reverse("core:about")).content.decode("utf-8")
        self.assertIn("<title>عنوان آزمایشی</title>", html)
        self.assertIn('<meta name="description" content="توضیح آزمایشی">', html)

    def test_default_titles_come_from_the_page_defaults(self):
        html = self.client.get(reverse("core:home")).content.decode("utf-8")
        self.assertIn("<title>%s</title>" % PAGE_DEFAULTS["home"][0], html)

    def test_block_robots_adds_noindex_only_when_enabled(self):
        marker = '<meta name="robots" content="noindex'
        self.assertNotContains(self.client.get(reverse("core:home")), marker)
        with self.settings(BLOCK_ROBOTS=True):
            self.assertContains(self.client.get(reverse("core:home")), marker)

    def test_navigation_marks_the_current_page(self):
        response = self.client.get(reverse("core:about"))
        active = [item["key"] for item in response.context["nav_items"] if item["active"]]
        self.assertEqual(active, ["about"])

    def test_footer_lists_only_active_services(self):
        Service.objects.create(title="خدمت فعال", slug="active-one", order=1)
        Service.objects.create(title="خدمت غیرفعال", slug="inactive-one", order=2, is_active=False)
        response = self.client.get(reverse("core:about"))
        self.assertEqual([s.slug for s in response.context["footer_services"]], ["active-one"])

    def test_security_headers(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["Referrer-Policy"], "same-origin")


@NO_SSL
class RobotsAndSitemapTests(TestCase):
    def test_robots_txt(self):
        response = self.client.get("/robots.txt")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/plain", response["Content-Type"])
        lines = response.content.decode("utf-8").splitlines()
        self.assertIn("User-agent: *", lines)
        self.assertIn("Disallow: /%s" % settings.ADMIN_URL, lines)
        self.assertIn("Sitemap: %s/sitemap.xml" % settings.SITE_URL, lines)

    def test_robots_txt_blocks_everything_on_a_staging_site(self):
        with self.settings(BLOCK_ROBOTS=True):
            lines = self.client.get("/robots.txt").content.decode("utf-8").splitlines()
        self.assertIn("Disallow: /", lines)
        self.assertFalse([line for line in lines if line.startswith("Sitemap:")])

    def test_sitemap_lists_pages_and_only_published_detail_pages(self):
        Service.objects.create(title="خدمت دارای صفحه", slug="with-detail", details="شرح\nبند دوم")
        Service.objects.create(title="خدمت بدون صفحه", slug="no-detail")
        Service.objects.create(title="خدمت غیرفعال", slug="inactive-detail", details="شرح", is_active=False)
        Project.objects.create(title="پروژهٔ دارای صفحه", slug="p-with-detail", description="شرح")
        Project.objects.create(title="پروژهٔ بدون صفحه", slug="p-no-detail")
        Project.objects.create(title="پروژهٔ غیرفعال", slug="p-inactive", description="شرح", is_active=False)

        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        self.assertIn("xml", response["Content-Type"])
        xml = response.content.decode("utf-8")
        for name in STATIC_PAGES:
            self.assertIn("<loc>%s%s</loc>" % (settings.SITE_URL, reverse(name)), xml)
        self.assertIn("<loc>%s/services/with-detail/</loc>" % settings.SITE_URL, xml)
        self.assertIn("<loc>%s/projects/p-with-detail/</loc>" % settings.SITE_URL, xml)
        for slug in ("no-detail", "inactive-detail", "p-no-detail", "p-inactive"):
            self.assertNotIn(slug, xml)


# --------------------------------------------------------------------------------------------
# پنل مدیریت
# --------------------------------------------------------------------------------------------
@NO_SSL
class AdminSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_user = get_user_model().objects.create_superuser("tester", "tester@example.com", "S3cure-pass-for-tests")

    def setUp(self):
        self.client.force_login(self.admin_user)

    def test_admin_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])

    def test_admin_url_comes_from_settings(self):
        self.assertEqual(reverse("admin:index"), "/" + settings.ADMIN_URL)

    def test_every_registered_model_has_working_list_and_add_pages(self):
        for model in admin.site._registry:
            opts = model._meta
            label = "%s_%s" % (opts.app_label, opts.model_name)
            with self.subTest(model=label):
                changelist = self.client.get(reverse("admin:%s_changelist" % label), follow=True)
                self.assertEqual(changelist.status_code, 200)
                add = self.client.get(reverse("admin:%s_add" % label))
                self.assertIn(add.status_code, (200, 403))  # ۴۰۳: مدل‌هایی که افزودن دستی ندارند

    def test_change_forms_open_for_existing_objects(self):
        partner = Partner.objects.create(name="مجموعهٔ آزمایشی")
        category = ProjectCategory.objects.create(title="دستهٔ آزمایشی", slug="test-category")
        samples = [
            SiteSettings.load(),
            PageSEO.objects.create(page="home"),
            Advantage.objects.create(title="مزیت"),
            VisionItem.objects.create(title="محور"),
            Service.objects.create(title="خدمت", slug="svc"),
            ServiceFeature.objects.create(title="نکته"),
            partner,
            category,
            Project.objects.create(title="پروژه", slug="prj", partner=partner, category=category),
            Certificate.objects.create(title="مدرک"),
            ContactMessage.objects.create(
                name="الف", phone="09121234567", subject="موضوع", message="متن پیام آزمایشی"
            ),
        ]
        ServiceChip.objects.create(service=samples[4], text="مورد فهرست")
        for obj in samples:
            opts = obj._meta
            url = reverse("admin:%s_%s_change" % (opts.app_label, opts.model_name), args=[obj.pk])
            with self.subTest(obj=repr(obj)):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_site_settings_is_a_singleton_in_the_admin(self):
        response = self.client.get(reverse("admin:core_sitesettings_changelist"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].endswith("/core/sitesettings/1/change/"))
        self.assertEqual(self.client.get(reverse("admin:core_sitesettings_add")).status_code, 403)

    def test_contact_messages_cannot_be_added_by_hand_but_can_be_marked(self):
        self.assertEqual(self.client.get(reverse("admin:contact_contactmessage_add")).status_code, 403)
        message = ContactMessage.objects.create(
            name="الف", phone="09121234567", subject="موضوع", message="متن پیام آزمایشی"
        )
        self.assertEqual(message.status, "new")
        url = reverse("admin:contact_contactmessage_changelist")
        self.client.post(url, {"action": "mark_reviewed", "_selected_action": [message.pk]}, follow=True)
        message.refresh_from_db()
        self.assertEqual(message.status, "reviewed")
        self.client.post(url, {"action": "mark_answered", "_selected_action": [message.pk]}, follow=True)
        message.refresh_from_db()
        self.assertEqual(message.status, "answered")


# --------------------------------------------------------------------------------------------
# داده‌های اولیه و پشتیبان‌گیری
# --------------------------------------------------------------------------------------------
@NO_SSL
class SeedAndBackupTests(TempMediaMixin, TestCase):
    def run_seed(self, *args):
        out = io.StringIO()
        call_command("seed_initial_data", *args, stdout=out)
        return out.getvalue()

    def counts(self):
        return {
            "services": Service.objects.count(),
            "partners": Partner.objects.count(),
            "projects": Project.objects.count(),
            "page_seo": PageSEO.objects.count(),
            "advantages": Advantage.objects.count(),
        }

    def test_seed_loads_the_documented_content_and_invents_nothing(self):
        self.run_seed()
        self.assertEqual(Service.objects.count(), len(seed.SERVICES))
        self.assertEqual(Partner.objects.count(), len(seed.PARTNERS))
        self.assertEqual(Project.objects.count(), len(seed.PROJECTS))
        self.assertEqual(PageSEO.objects.count(), len(PAGE_DEFAULTS))
        self.assertEqual(Certificate.objects.count(), 0)  # هیچ گواهینامه‌ای ساخته نمی‌شود
        self.assertFalse(ContactMessage.objects.exists())
        # هیچ صفحهٔ جزئیاتی با متن ساختگی ساخته نمی‌شود
        self.assertFalse(Service.objects.exclude(details="").exists())
        self.assertFalse(Project.objects.exclude(description="").exists())
        self.assertTrue(all(not project.has_detail for project in Project.objects.all()))

    def test_seed_is_idempotent_and_never_overwrites_edits(self):
        self.run_seed()
        before = self.counts()
        service = Service.objects.get(slug="container-repair")
        service.summary = "متن ویرایش‌شده توسط مدیر"
        service.save()
        output = self.run_seed()
        self.assertIn("0 مورد جدید", output)
        self.assertEqual(self.counts(), before)
        service.refresh_from_db()
        self.assertEqual(service.summary, "متن ویرایش‌شده توسط مدیر")

    def test_seed_can_skip_the_design_images(self):
        self.run_seed("--no-images")
        self.assertFalse(Service.objects.exclude(image="").exists())
        self.assertFalse(Partner.objects.exclude(logo="").exists())

    def test_seed_attaches_the_design_images(self):
        self.run_seed()
        service = Service.objects.get(slug="container-repair")
        self.assertTrue(service.image.name.startswith("services/"))
        self.assertTrue(Path(settings.MEDIA_ROOT, service.image.name).is_file())

    def test_site_pages_render_with_seeded_content(self):
        self.run_seed()
        for name in STATIC_PAGES:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        projects = self.client.get(reverse("projects:list")).context["projects"]
        self.assertEqual(len(projects), len(seed.PROJECTS))

    def test_backup_and_restore_roundtrip(self):
        self.run_seed()
        expected = self.counts()
        backup_dir = tempfile.mkdtemp(prefix="ssc-test-backup-")
        self.addCleanup(shutil.rmtree, backup_dir, ignore_errors=True)

        call_command("backup_site", output_dir=backup_dir, stdout=io.StringIO())
        archives = list(Path(backup_dir).glob("ssc-backup-*.zip"))
        self.assertEqual(len(archives), 1)
        with zipfile.ZipFile(str(archives[0])) as archive:
            names = archive.namelist()
            self.assertIn("README.txt", names)
            self.assertIn("data.json", names)
            self.assertTrue([name for name in names if name.startswith("media/services/")])
            rows = json.loads(archive.read("data.json").decode("utf-8"))
        self.assertTrue([row for row in rows if row["model"] == "services.service"])
        self.assertFalse([row for row in rows if row["model"] in ("sessions.session", "admin.logentry")])

        Service.objects.all().delete()
        Project.objects.all().delete()
        Partner.objects.all().delete()
        self.assertEqual(Service.objects.count(), 0)

        call_command("restore_site", str(archives[0]), stdout=io.StringIO())
        self.assertEqual(self.counts(), expected)
        self.assertTrue(Service.objects.get(slug="container-repair").chips.exists())

    def test_backup_keeps_only_the_requested_number_of_archives(self):
        backup_dir = Path(tempfile.mkdtemp(prefix="ssc-test-backup-"))
        self.addCleanup(shutil.rmtree, str(backup_dir), ignore_errors=True)
        for stamp in ("20200101-000000", "20200102-000000", "20200103-000000"):
            (backup_dir / ("ssc-backup-%s.zip" % stamp)).write_bytes(b"old")
        call_command("backup_site", output_dir=str(backup_dir), keep=2, stdout=io.StringIO())
        remaining = sorted(path.name for path in backup_dir.glob("ssc-backup-*.zip"))
        self.assertEqual(len(remaining), 2)
        self.assertNotIn("ssc-backup-20200101-000000.zip", remaining)
