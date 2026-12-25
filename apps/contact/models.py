from django.db import models


class ContactMessage(models.Model):
    """پیام ارسال‌شده از فرم تماس. فقط اطلاعات لازم ذخیره می‌شود (آی‌پی و اطلاعات مرورگر ذخیره نمی‌شود)."""

    name = models.CharField("نام و نام خانوادگی", max_length=120)
    company = models.CharField("نام شرکت", max_length=150, blank=True)
    phone = models.CharField("شماره تماس", max_length=30)
    email = models.EmailField("ایمیل", blank=True)
    subject = models.CharField("موضوع", max_length=200)
    message = models.TextField("متن پیام")
    created_at = models.DateTimeField("زمان ارسال", auto_now_add=True, db_index=True)
    status = models.CharField(
        "وضعیت پیگیری",
        max_length=20,
        db_index=True,
        default="new",
        choices=[("new", "جدید"), ("reviewed", "بررسی‌شده"), ("answered", "پاسخ داده‌شده")],
    )
    admin_note = models.TextField("یادداشت داخلی", blank=True, help_text="فقط برای مدیران؛ در سایت نمایش داده نمی‌شود.")

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "پیام تماس"
        verbose_name_plural = "پیام‌های تماس"

    def __str__(self):
        return "%s — %s" % (self.name, self.subject)
