"""آزمون‌های بخش گواهینامه‌ها: نمایش فقط مدارک فعال و معتبر، تصویر/PDF و اعتبارسنجی فایل.

اجرا:   python manage.py test apps.certificates
"""
import datetime

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.certificates.models import Certificate
from apps.core.templatetags.ssc_tags import jdate
from apps.core.utils.fakes import TempMediaMixin, pdf_upload, png_upload


@override_settings(SECURE_SSL_REDIRECT=False)
class CertificatePagesTests(TempMediaMixin, TestCase):
    def setUp(self):
        self.today = timezone.localdate()

    def make(self, title, **kwargs):
        return Certificate.objects.create(title=title, **kwargs)

    def test_empty_state_does_not_claim_any_certificate(self):
        response = self.client.get("/certificates/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["certificates"]), 0)
        self.assertContains(response, "گواهینامه‌ها پس از تأیید نهایی منتشر می‌شوند")
        self.assertNotContains(response, 'class="card cert"')
        self.assertNotContains(response, "ISO")
        self.assertNotContains(response, 'id="lightbox-template"')

    def test_only_active_and_unexpired_certificates_are_listed(self):
        one_day = datetime.timedelta(days=1)
        open_ended = self.make("مدرک بدون تاریخ", order=1)
        ends_today = self.make("مدرک تا امروز", valid_until=self.today, order=2)
        ends_later = self.make("مدرک تا فردا", valid_until=self.today + one_day, order=3)
        self.make("مدرک منقضی", valid_until=self.today - one_day, order=4)
        self.make("مدرک غیرفعال", is_active=False, order=5)
        self.make("مدرک غیرفعال و منقضی", is_active=False, valid_until=self.today - one_day, order=6)

        response = self.client.get("/certificates/")
        self.assertEqual(list(response.context["certificates"]), [open_ended, ends_today, ends_later])
        for shown in ("مدرک بدون تاریخ", "مدرک تا امروز", "مدرک تا فردا"):
            self.assertContains(response, "<h3>%s</h3>" % shown)
        for hidden in ("مدرک منقضی", "مدرک غیرفعال"):
            self.assertNotContains(response, hidden)

    def test_a_certificate_expires_by_itself_when_its_date_passes(self):
        certificate = self.make("مدرک موقت", valid_until=self.today)
        self.assertContains(self.client.get("/certificates/"), "مدرک موقت")
        Certificate.objects.filter(pk=certificate.pk).update(valid_until=self.today - datetime.timedelta(days=1))
        self.assertNotContains(self.client.get("/certificates/"), "مدرک موقت")

    def test_validity_date_is_shown_in_the_jalali_calendar(self):
        valid_until = self.today + datetime.timedelta(days=30)
        self.make("مدرک تاریخ‌دار", valid_until=valid_until)
        self.assertContains(self.client.get("/certificates/"), "اعتبار تا %s" % jdate(valid_until))

    def test_image_and_pdf_are_linked(self):
        certificate = self.make("مدرک مصور", image=png_upload("scan.png"), file=pdf_upload("scan.pdf"))
        response = self.client.get("/certificates/")
        self.assertContains(response, 'href="%s" data-lightbox' % certificate.image.url)
        self.assertContains(response, 'src="%s" alt="مدرک مصور" loading="lazy"' % certificate.image.url)
        self.assertContains(response, 'href="%s" target="_blank" rel="noopener"' % certificate.file.url)
        self.assertContains(response, 'id="lightbox-template"')

    def test_certificate_without_image_gets_a_placeholder(self):
        self.make("مدرک بدون تصویر", description="توضیح کوتاه مدرک")
        response = self.client.get("/certificates/")
        self.assertContains(response, '<div class="cert__img">')
        self.assertContains(response, "توضیح کوتاه مدرک")
        self.assertNotContains(response, "مشاهده فایل PDF")

    def test_uploads_get_random_names(self):
        certificate = self.make("مدرک", image=png_upload("اسکن.png"), file=pdf_upload("فایل.pdf"))
        self.assertRegex(certificate.image.name, r"^certificates/[0-9a-f]{16}\.png$")
        self.assertRegex(certificate.file.name, r"^certificates/[0-9a-f]{16}\.pdf$")


class CertificateValidationTests(TestCase):
    def test_a_pdf_must_really_be_a_pdf(self):
        fake = Certificate(title="مدرک", file=pdf_upload("fake.pdf", b"<html>not a pdf</html>"))
        with self.assertRaises(ValidationError) as caught:
            fake.full_clean()
        self.assertIn("file", caught.exception.message_dict)

    def test_a_real_pdf_is_accepted(self):
        Certificate(title="مدرک", file=pdf_upload()).full_clean()

    def test_only_safe_image_types_are_accepted(self):
        for name in ("scan.gif", "scan.svg", "scan.php"):
            with self.subTest(name=name):
                bad = Certificate(title="مدرک", image=SimpleUploadedFile(name, b"GIF89a", content_type="image/gif"))
                with self.assertRaises(ValidationError) as caught:
                    bad.full_clean()
                self.assertIn("image", caught.exception.message_dict)
        Certificate(title="مدرک", image=png_upload("scan.png")).full_clean()

    def test_title_is_required_and_str_is_the_title(self):
        with self.assertRaises(ValidationError) as caught:
            Certificate(title="").full_clean()
        self.assertIn("title", caught.exception.message_dict)
        self.assertEqual(str(Certificate(title="عنوان مدرک")), "عنوان مدرک")
