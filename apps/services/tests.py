"""آزمون‌های بخش خدمات: مدل، فهرست، صفحهٔ جزئیات، فعال/غیرفعال و سئوی هر خدمت.

اجرا:   python manage.py test apps.services
"""
from django.conf import settings
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings

from apps.core.models import SiteSettings
from apps.core.utils.fakes import TempMediaMixin, png_upload
from apps.services.models import Service, ServiceChip, ServiceFeature


class ServiceModelTests(TestCase):
    def test_detail_page_exists_only_when_details_are_written(self):
        plain = Service.objects.create(title="ساده", slug="plain")
        blank = Service.objects.create(title="فقط فاصله", slug="blank", details="  \n  ")
        full = Service.objects.create(title="کامل", slug="full", details="شرح کامل")
        self.assertFalse(plain.has_detail)
        self.assertFalse(blank.has_detail)
        self.assertTrue(full.has_detail)
        self.assertEqual(plain.get_absolute_url(), "/services/#plain")
        self.assertEqual(full.get_absolute_url(), "/services/full/")

    def test_fallbacks_for_alt_text_and_short_title(self):
        service = Service(title="تعمیر کانتینر")
        self.assertEqual(service.alt_text, "تعمیر کانتینر")
        self.assertEqual(service.short_title, "تعمیر کانتینر")
        service.image_alt = "کارگاه تعمیر"
        service.chip_label = "تعمیرات"
        self.assertEqual(service.alt_text, "کارگاه تعمیر")
        self.assertEqual(service.short_title, "تعمیرات")

    def test_slug_must_be_unique(self):
        Service.objects.create(title="الف", slug="same")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Service.objects.create(title="ب", slug="same")

    def test_services_are_ordered_by_the_order_field(self):
        later = Service.objects.create(title="دوم", slug="later", order=5)
        first = Service.objects.create(title="اول", slug="first", order=1)
        self.assertEqual(list(Service.objects.all()), [first, later])

    def test_deleting_a_service_deletes_its_chips(self):
        service = Service.objects.create(title="الف", slug="a")
        ServiceChip.objects.create(service=service, text="مورد")
        service.delete()
        self.assertEqual(ServiceChip.objects.count(), 0)


class ServiceImageTests(TempMediaMixin, TestCase):
    def test_banner_image_wins_for_the_page_image(self):
        service = Service.objects.create(title="الف", slug="a", image=png_upload("one.png"))
        self.assertEqual(service.page_image_url, service.image_url)
        service.banner_image = png_upload("two.png")
        service.save()
        self.assertNotEqual(service.page_image_url, service.image_url)
        self.assertEqual(service.page_image_url, service.banner_image.url)

    def test_uploaded_files_get_random_names_and_big_images_are_shrunk(self):
        from PIL import Image

        service = Service.objects.create(title="الف", slug="a", image=png_upload("عکس من.png", size=(3000, 1500)))
        self.assertRegex(service.image.name, r"^services/[0-9a-f]{16}\.png$")
        with Image.open(service.image.path) as stored:
            self.assertLessEqual(max(stored.size), 2000)


@override_settings(SECURE_SSL_REDIRECT=False)
class ServicePagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.plain = Service.objects.create(title="خدمت ساده", slug="plain", summary="خلاصهٔ خدمت ساده", order=1)
        cls.full = Service.objects.create(
            title="خدمت کامل",
            slug="full",
            eyebrow="برچسب کوچک",
            summary="خلاصهٔ خدمت کامل",
            details="بند اول شرح\nبند دوم شرح",
            sub_label="فهرست زیر شرح",
            order=2,
        )
        cls.hidden = Service.objects.create(title="خدمت پنهان", slug="hidden", details="شرح پنهان", is_active=False, order=3)
        ServiceChip.objects.create(service=cls.full, text="مورد اول", latin_text="Dry · DC", order=1)
        ServiceFeature.objects.create(title="نکتهٔ فعال", order=1)
        ServiceFeature.objects.create(title="نکتهٔ پنهان", order=2, is_active=False)
        cls.site = SiteSettings.load()

    def test_list_shows_only_active_services_in_order(self):
        response = self.client.get("/services/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["services"]), [self.plain, self.full])
        self.assertContains(response, 'id="plain"')
        self.assertContains(response, 'id="full"')
        self.assertNotContains(response, "خدمت پنهان")
        self.assertNotContains(response, "شرح پنهان")

    def test_list_links_to_detail_pages_only_for_services_that_have_one(self):
        response = self.client.get("/services/")
        self.assertContains(response, 'href="/services/full/"')
        self.assertNotContains(response, 'href="/services/plain/"')

    def test_list_shows_only_active_feature_highlights(self):
        response = self.client.get("/services/")
        self.assertContains(response, "نکتهٔ فعال")
        self.assertNotContains(response, "نکتهٔ پنهان")

    def test_list_works_with_no_services_at_all(self):
        Service.objects.all().delete()
        response = self.client.get("/services/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>خدمات</h1>")

    def test_detail_page_content(self):
        response = self.client.get("/services/full/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>خدمت کامل</h1>")
        self.assertContains(response, "<p>بند اول شرح</p>")
        self.assertContains(response, "<p>بند دوم شرح</p>")
        self.assertContains(response, "برچسب کوچک")
        self.assertContains(response, "فهرست زیر شرح")
        self.assertContains(response, "مورد اول")
        self.assertContains(response, "(Dry · DC)")
        self.assertEqual(list(response.context["other_services"]), [self.plain])

    def test_detail_page_seo(self):
        response = self.client.get("/services/full/")
        self.assertContains(response, "<title>خدمت کامل | %s</title>" % self.site.name_fa)
        self.assertContains(response, '<link rel="canonical" href="%s/services/full/">' % settings.SITE_URL)
        self.assertContains(response, '<meta name="description" content="خلاصهٔ خدمت کامل">')

    def test_custom_meta_fields_override_the_defaults(self):
        Service.objects.filter(pk=self.full.pk).update(meta_title="عنوان سئوی سفارشی", meta_description="توضیح سئوی سفارشی")
        response = self.client.get("/services/full/")
        self.assertContains(response, "<title>عنوان سئوی سفارشی</title>")
        self.assertContains(response, '<meta name="description" content="توضیح سئوی سفارشی">')
        self.assertContains(response, '<meta property="og:title" content="عنوان سئوی سفارشی">')

    def test_service_without_details_redirects_to_its_section_on_the_list_page(self):
        response = self.client.get("/services/plain/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/services/#plain")

    def test_inactive_and_unknown_services_are_404(self):
        for slug in ("hidden", "does-not-exist"):
            with self.subTest(slug=slug):
                response = self.client.get("/services/%s/" % slug)
                self.assertEqual(response.status_code, 404)
                self.assertContains(response, "noindex", status_code=404)

    def test_deactivating_a_service_removes_it_from_the_site_immediately(self):
        self.assertEqual(self.client.get("/services/full/").status_code, 200)
        Service.objects.filter(pk=self.full.pk).update(is_active=False)
        self.assertEqual(self.client.get("/services/full/").status_code, 404)
        self.assertNotContains(self.client.get("/services/"), "خدمت کامل")
