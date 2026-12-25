"""آزمون‌های فرم تماس: اعتبارسنجی سمت سرور، ضد اسپم، ذخیرهٔ حداقلی و ایمیل اختیاری.

اجرا:   python manage.py test apps.contact
"""
import time
from datetime import timedelta
from unittest import mock

from django.core import mail, signing
from django.core.cache import cache
from django.test import Client, SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.contact.forms import MAX_FORM_AGE_SECONDS, TOKEN_SALT, ContactForm, check_form_token, make_form_token
from apps.contact.models import ContactMessage
from apps.contact.views import RATE_LIMIT
from apps.core.models import SiteSettings

LOCMEM_CACHE = {
    "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "ssc-contact-tests"}
}


def aged_token(age_seconds=10):
    """توکنی که چند ثانیه پیش صادر شده است (مثل کاربری که فرم را باز کرده و پر کرده)."""
    return signing.TimestampSigner(salt=TOKEN_SALT).sign(str(int(time.time()) - age_seconds))


def valid_data(**changes):
    data = {
        "name": "علی رضایی",
        "company": "",
        "phone": "۰۹۱۲۱۲۳۴۵۶۷",
        "email": "",
        "subject": "درخواست قیمت",
        "message": "سلام، برای تعمیر چند کانتینر نیاز به هماهنگی داریم؛ لطفاً تماس بگیرید.",
        "website": "",
        "form_token": aged_token(),
    }
    data.update(changes)
    return data


class FormTokenTests(SimpleTestCase):
    def test_a_token_that_was_just_issued_is_too_fast(self):
        self.assertEqual(check_form_token(make_form_token()), "too_fast")

    def test_a_token_a_few_seconds_old_is_accepted(self):
        self.assertIsNone(check_form_token(aged_token(10)))

    def test_garbage_empty_tampered_and_foreign_tokens_are_invalid(self):
        good = aged_token()
        tampered = good[:-1] + ("A" if good[-1] != "A" else "B")
        foreign = signing.TimestampSigner(salt="another.salt").sign(str(int(time.time()) - 10))
        for token in ("garbage", "", None, tampered, foreign):
            with self.subTest(token=token):
                self.assertEqual(check_form_token(token), "invalid")

    def test_an_old_token_expires(self):
        token = aged_token()
        later = time.time() + MAX_FORM_AGE_SECONDS + 60
        with mock.patch("time.time", return_value=later):
            self.assertEqual(check_form_token(token), "expired")


class ContactFormTests(SimpleTestCase):
    def test_valid_submission_is_normalised(self):
        form = ContactForm(valid_data(name="  علی   رضایی ", subject=" درخواست   قیمت "))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["name"], "علی رضایی")
        self.assertEqual(form.cleaned_data["subject"], "درخواست قیمت")
        self.assertEqual(form.cleaned_data["phone"], "09121234567")  # ارقام فارسی به لاتین

    def test_required_fields(self):
        form = ContactForm({"form_token": aged_token()})
        self.assertFalse(form.is_valid())
        self.assertEqual({"name", "phone", "subject", "message"}, set(form.errors))

    def test_phone_validation(self):
        for good in ("09121234567", "+98 912 123 4567", "(021) 8888-1234", "۰۷۶۳۳۶۸۶۵۶۲"):
            with self.subTest(good=good):
                self.assertTrue(ContactForm(valid_data(phone=good)).is_valid())
        for bad in ("123", "abcdefgh", "+", "0912-12", "0" * 16):
            with self.subTest(bad=bad):
                form = ContactForm(valid_data(phone=bad))
                self.assertFalse(form.is_valid())
                self.assertIn("phone", form.errors)

    def test_message_length_limits(self):
        self.assertIn("message", ContactForm(valid_data(message="ا" * 9)).errors)
        self.assertTrue(ContactForm(valid_data(message="ا" * 10)).is_valid())
        self.assertTrue(ContactForm(valid_data(message="ا" * 3000)).is_valid())
        self.assertIn("message", ContactForm(valid_data(message="ا" * 3001)).errors)

    def test_name_and_subject_length_limits(self):
        self.assertTrue(ContactForm(valid_data(name="ا" * 120)).is_valid())
        self.assertIn("name", ContactForm(valid_data(name="ا" * 121)).errors)
        self.assertTrue(ContactForm(valid_data(subject="ا" * 200)).is_valid())
        self.assertIn("subject", ContactForm(valid_data(subject="ا" * 201)).errors)

    def test_at_most_two_links_in_a_message(self):
        two = "لطفاً https://a.example و www.b.example را ببینید؛ ممنون."
        three = "https://a.example و https://b.example و https://c.example را ببینید."
        self.assertTrue(ContactForm(valid_data(message=two)).is_valid())
        self.assertIn("message", ContactForm(valid_data(message=three)).errors)

    def test_email_is_optional_but_must_be_valid(self):
        self.assertTrue(ContactForm(valid_data(email="")).is_valid())
        self.assertTrue(ContactForm(valid_data(email="visitor@example.com")).is_valid())
        self.assertIn("email", ContactForm(valid_data(email="not-an-email")).errors)

    def test_bad_or_too_fast_tokens_are_form_level_errors(self):
        for token in ("garbage", "", make_form_token()):
            with self.subTest(token=token):
                form = ContactForm(valid_data(form_token=token))
                self.assertFalse(form.is_valid())
                self.assertEqual(len(form.non_field_errors()), 1)


@override_settings(CACHES=LOCMEM_CACHE, SECURE_SSL_REDIRECT=False)
class ContactViewTests(TestCase):
    def setUp(self):
        cache.clear()
        self.url = reverse("contact:contact")

    def post(self, **changes):
        return self.client.post(self.url, valid_data(**changes))

    def test_get_renders_the_form_with_a_fresh_token_and_is_not_cached(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        for marker in ("data-contact-form", 'name="form_token"', 'name="website"', 'name="csrfmiddlewaretoken"'):
            self.assertContains(response, marker)
        self.assertEqual(check_form_token(response.context["form_token"]), "too_fast")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertNotContains(response, "پیام شما ثبت شد")

    def test_valid_post_saves_the_message_and_redirects(self):
        response = self.post(company="شرکت نمونه", email="visitor@example.com")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/contact/?sent=1#contact-form")
        message = ContactMessage.objects.get()
        self.assertEqual(message.name, "علی رضایی")
        self.assertEqual(message.company, "شرکت نمونه")
        self.assertEqual(message.phone, "09121234567")
        self.assertEqual(message.email, "visitor@example.com")
        self.assertEqual(message.subject, "درخواست قیمت")
        self.assertEqual(message.status, "new")
        self.assertContains(self.client.get("/contact/?sent=1"), "پیام شما ثبت شد")

    def test_only_the_necessary_fields_are_stored(self):
        names = {field.name for field in ContactMessage._meta.get_fields()}
        self.assertEqual(
            names,
            {"id", "name", "company", "phone", "email", "subject", "message", "created_at", "status", "admin_note"},
        )

    def test_invalid_post_shows_errors_keeps_the_input_and_stores_nothing(self):
        response = self.post(phone="12")
        self.assertEqual(response.status_code, 200)
        self.assertIn("phone", response.context["form"].errors)
        self.assertContains(response, "has-error")
        self.assertContains(response, 'value="علی رضایی"')
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_honeypot_looks_like_success_but_stores_nothing(self):
        response = self.post(website="http://spam.example")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/contact/?sent=1#contact-form")
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_missing_or_instant_token_is_rejected(self):
        for token in ("", make_form_token()):
            with self.subTest(token=token):
                response = self.post(form_token=token)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].non_field_errors())
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_identical_messages_are_stored_once_within_fifteen_minutes(self):
        self.assertEqual(self.post().status_code, 302)
        self.assertEqual(self.post(form_token=aged_token()).status_code, 302)  # برای کاربر موفق به نظر می‌رسد
        self.assertEqual(ContactMessage.objects.count(), 1)
        ContactMessage.objects.update(created_at=timezone.now() - timedelta(minutes=20))
        self.post(form_token=aged_token())
        self.assertEqual(ContactMessage.objects.count(), 2)

    def test_rate_limit_per_visitor(self):
        for number in range(RATE_LIMIT):
            response = self.post(message="پیام شمارهٔ %d برای بررسی محدودیت ارسال" % number)
            self.assertEqual(response.status_code, 302)
        blocked = self.post(message="پیام اضافه برای بررسی محدودیت ارسال")
        self.assertEqual(blocked.status_code, 200)
        self.assertTrue(blocked.context["form"].non_field_errors())
        self.assertEqual(ContactMessage.objects.count(), RATE_LIMIT)
        cache.clear()  # گذشت زمان
        self.assertEqual(self.post(message="پیام بعد از پایان بازهٔ محدودیت").status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), RATE_LIMIT + 1)

    def test_an_unavailable_cache_never_blocks_the_form(self):
        broken = mock.MagicMock()
        broken.get.side_effect = RuntimeError("cache down")
        broken.incr.side_effect = RuntimeError("cache down")
        broken.set.side_effect = RuntimeError("cache down")
        with mock.patch("apps.contact.views.cache", broken), self.assertLogs("apps.contact.views", level="WARNING"):
            response = self.post()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_csrf_protection_is_enforced(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(self.url, valid_data())
        self.assertEqual(response.status_code, 403)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_form_can_be_switched_off_in_the_admin_settings(self):
        site = SiteSettings.load()
        site.contact_form_enabled = False
        site.save()
        page = self.client.get(self.url)
        self.assertNotContains(page, "data-contact-form")
        self.assertContains(page, "غیرفعال")
        response = self.post()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/contact/")
        self.assertEqual(ContactMessage.objects.count(), 0)


@override_settings(CACHES=LOCMEM_CACHE, SECURE_SSL_REDIRECT=False)
class ContactNotificationTests(TestCase):
    """ایمیل اعلان فقط وقتی SMTP تنظیم شده باشد (CONTACT_EMAIL_ENABLED) ارسال می‌شود."""

    def setUp(self):
        cache.clear()
        self.url = reverse("contact:contact")

    @override_settings(CONTACT_EMAIL_ENABLED=False)
    def test_no_email_without_smtp(self):
        self.client.post(self.url, valid_data())
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(ContactMessage.objects.count(), 1)

    @override_settings(CONTACT_EMAIL_ENABLED=True, CONTACT_NOTIFY_EMAIL="office@example.com")
    def test_email_goes_to_the_configured_recipient(self):
        self.client.post(self.url, valid_data(email="visitor@example.com"))
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.to, ["office@example.com"])
        self.assertEqual(message.reply_to, ["visitor@example.com"])
        self.assertIn("درخواست قیمت", message.subject)
        self.assertIn("09121234567", message.body)

    @override_settings(CONTACT_EMAIL_ENABLED=True, CONTACT_NOTIFY_EMAIL="")
    def test_recipient_falls_back_to_the_company_email(self):
        site = SiteSettings.load()
        self.client.post(self.url, valid_data())
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [site.contact_notify_email or site.email])

    @override_settings(CONTACT_EMAIL_ENABLED=True, CONTACT_NOTIFY_EMAIL="office@example.com")
    def test_a_mail_failure_never_loses_the_message(self):
        with mock.patch("apps.contact.views.EmailMessage") as email_class, self.assertLogs("apps.contact.views", "ERROR"):
            email_class.return_value.send.side_effect = RuntimeError("smtp down")
            response = self.client.post(self.url, valid_data())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    @override_settings(CONTACT_EMAIL_ENABLED=True, CONTACT_NOTIFY_EMAIL="office@example.com")
    def test_honeypot_and_invalid_submissions_send_nothing(self):
        self.client.post(self.url, valid_data(website="http://spam.example"))
        self.client.post(self.url, valid_data(phone="1"))
        self.assertEqual(len(mail.outbox), 0)


class ContactMessageModelTests(TestCase):
    def test_newest_messages_come_first_and_str_is_readable(self):
        first = ContactMessage.objects.create(name="الف", phone="09120000001", subject="اول", message="متن پیام اول")
        second = ContactMessage.objects.create(name="ب", phone="09120000002", subject="دوم", message="متن پیام دوم")
        self.assertEqual(list(ContactMessage.objects.all()), [second, first])
        self.assertEqual(str(first), "الف — اول")
