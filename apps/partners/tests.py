"""آزمون‌های بخش مشتریان و همکاران: لوگوی عریض، اعتبارسنجی وب‌سایت، فهرست و نمایش در صفحهٔ اصلی.

اجرا:   python manage.py test apps.partners
"""
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase, override_settings

from apps.core.utils.fakes import TempMediaMixin, png_upload
from apps.partners.models import Partner, is_wide_logo


class LogoShapeTests(SimpleTestCase):
    def test_wide_logo_threshold_is_two_point_two(self):
        for width, height in ((220, 100), (600, 100), (1672, 690)):
            with self.subTest(size=(width, height)):
                self.assertTrue(is_wide_logo(width, height))
        for width, height in ((219, 100), (100, 100), (100, 300)):
            with self.subTest(size=(width, height)):
                self.assertFalse(is_wide_logo(width, height))

    def test_missing_dimensions_are_never_wide(self):
        for width, height in ((None, 100), (100, None), (0, 100), (100, 0), (None, None)):
            with self.subTest(size=(width, height)):
                self.assertFalse(is_wide_logo(width, height))


class PartnerModelTests(TempMediaMixin, TestCase):
    def test_logo_dimensions_are_stored_and_drive_the_wide_flag(self):
        wide = Partner.objects.create(name="لوگوی عریض", logo=png_upload("wide.png", size=(440, 100)))
        square = Partner.objects.create(name="لوگوی مربع", logo=png_upload("square.png", size=(120, 120)))
        self.assertEqual((wide.logo_width, wide.logo_height), (440, 100))
        self.assertTrue(wide.logo_is_wide)
        self.assertEqual((square.logo_width, square.logo_height), (120, 120))
        self.assertFalse(square.logo_is_wide)

    def test_a_partner_without_logo_is_fine(self):
        partner = Partner.objects.create(name="بدون لوگو")
        self.assertFalse(partner.logo_is_wide)
        self.assertEqual(str(partner), "بدون لوگو")

    def test_partners_are_ordered_by_the_order_field(self):
        later = Partner.objects.create(name="دوم", order=5)
        first = Partner.objects.create(name="اول", order=1)
        self.assertEqual(list(Partner.objects.all()), [first, later])

    def test_website_must_be_a_real_web_address(self):
        Partner(name="الف", website="https://example.com").full_clean()
        Partner(name="ب").full_clean()  # وب‌سایت اختیاری است
        for unsafe in ("javascript:alert(1)", "data:text/html,hi", "example.com", "not a url"):
            with self.subTest(website=unsafe):
                with self.assertRaises(ValidationError) as caught:
                    Partner(name="ج", website=unsafe).full_clean()
                self.assertIn("website", caught.exception.message_dict)

    def test_relation_kind_is_limited_to_the_known_choices(self):
        Partner(name="الف", kind="customer").full_clean()
        with self.assertRaises(ValidationError) as caught:
            Partner(name="ب", kind="vip").full_clean()
        self.assertIn("kind", caught.exception.message_dict)


@override_settings(SECURE_SSL_REDIRECT=False)
class PartnerPagesTests(TempMediaMixin, TestCase):
    def setUp(self):
        self.linked = Partner.objects.create(
            name="همکار دارای سایت",
            website="https://partner.example/",
            kind="customer",
            logo=png_upload("wide.png", size=(440, 100)),
            order=1,
        )
        self.plain = Partner.objects.create(name="همکار بدون سایت", order=2, show_on_home=False)
        self.hidden = Partner.objects.create(name="همکار پنهان", order=3, is_active=False)

    def test_list_shows_only_active_partners_in_order(self):
        response = self.client.get("/partners/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["partners"]), [self.linked, self.plain])
        self.assertNotContains(response, "همکار پنهان")

    def test_external_links_are_safe(self):
        response = self.client.get("/partners/")
        self.assertContains(
            response,
            '<a href="https://partner.example/" rel="noopener noreferrer" target="_blank">همکار دارای سایت</a>',
        )
        self.assertContains(response, "<h3>همکار بدون سایت</h3>")

    def test_relation_kind_is_shown_only_when_it_is_filled_in(self):
        response = self.client.get("/partners/")
        self.assertContains(response, "<small>مشتری</small>")
        self.assertNotContains(response, "<small>همکار</small>")
        self.assertNotContains(response, "<small>سایر</small>")

    def test_logo_markup(self):
        response = self.client.get("/partners/")
        self.assertContains(response, 'class="wide"')
        self.assertContains(response, 'src="%s" width="440" height="100"' % self.linked.logo.url)
        self.assertContains(response, 'alt="همکار دارای سایت"')
        self.assertContains(response, 'loading="lazy"')
        self.assertContains(response, "partner__ph")  # جای‌نگه‌دار برای همکار بدون لوگو

    def test_empty_state(self):
        Partner.objects.all().delete()
        response = self.client.get("/partners/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "فهرست مشتریان و همکاران در دست تکمیل است")

    def test_home_page_shows_only_partners_marked_for_it(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["home_partners"]), [self.linked])
