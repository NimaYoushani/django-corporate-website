# Initial migration for the 'core' app (matches models.py).
# After any later change to models.py, run:  python manage.py makemigrations
import apps.core.upload
import apps.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='SiteSettings',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name_fa', models.CharField(default='سازگار صنعت کاسپین', max_length=120, verbose_name='نام فارسی شرکت')),
                ('name_en', models.CharField(default='Sazegar Sanaat Caspian', max_length=120, verbose_name='نام انگلیسی شرکت')),
                ('short_name', models.CharField(blank=True, default='SSC', max_length=30, verbose_name='نام اختصاری')),
                ('founded_year', models.PositiveSmallIntegerField(default=1393, verbose_name='سال تأسیس (شمسی)')),
                ('registration_number', models.CharField(blank=True, default='15058', help_text='شمارهٔ درج\u200cشده روی سربرگ. پیش از انتشار با کارفرما کنترل شود.', max_length=30, verbose_name='شماره ثبت')),
                ('show_registration_number', models.BooleanField(default=False, help_text='تا زمانی که شماره ثبت تأیید نهایی نشده، خاموش بماند.', verbose_name='نمایش شماره ثبت در صفحهٔ «درباره ما»')),
                ('headquarters', models.CharField(default='بندرعباس', max_length=80, verbose_name='دفتر مرکزی (شهر)')),
                ('activity_area', models.CharField(blank=True, default='اسکله شهید رجایی و مناطق ویژه اقتصادی', max_length=200, verbose_name='محدودهٔ فعالیت')),
                ('activity_field', models.CharField(blank=True, default='پیمانکاری و پشتیبانی صنایع دریایی و بندری', max_length=200, verbose_name='زمینهٔ فعالیت')),
                ('logo', models.ImageField(blank=True, height_field='logo_height', help_text='اختیاری. اگر خالی باشد لوگوی پیش\u200cفرض سایت نمایش داده می\u200cشود. PNG شفاف یا با زمینهٔ سرمه\u200cای پیشنهاد می\u200cشود.', upload_to=apps.core.upload.UploadTo('site'), validators=[apps.core.validators.validate_image_file], verbose_name='لوگوی سایت', width_field='logo_width')),
                ('logo_width', models.PositiveIntegerField(blank=True, editable=False, null=True)),
                ('logo_height', models.PositiveIntegerField(blank=True, editable=False, null=True)),
                ('address', models.CharField(blank=True, default='بندرعباس، چهارراه داماهی، ساختمان مهرهرمز، طبقه ۷، واحد ۳۳', max_length=255, verbose_name='نشانی')),
                ('postal_code', models.CharField(blank=True, default='79153-13715', max_length=20, verbose_name='کدپستی')),
                ('phone', models.CharField(blank=True, default='07633686562', max_length=30, verbose_name='تلفن دفتر')),
                ('mobile', models.CharField(blank=True, default='09302702239', max_length=30, verbose_name='موبایل')),
                ('email', models.EmailField(blank=True, default='sscaspian0098@gmail.com', max_length=254, verbose_name='ایمیل رسمی')),
                ('domain', models.CharField(blank=True, default='sscaspian.com', max_length=100, verbose_name='دامنه (برای نمایش در فوتر)')),
                ('map_embed_url', models.URLField(blank=True, help_text='اختیاری. فقط پس از دریافت موقعیت دقیق: لینک «اشتراک\u200cگذاری ← جاسازی نقشه» (Embed) را از گوگل\u200cمپس/نشان/OpenStreetMap اینجا بگذارید. اگر خالی باشد بخش نقشه نمایش داده نمی\u200cشود.', max_length=600, validators=[apps.core.validators.validate_https_url], verbose_name='نشانی نقشه (embed)')),
                ('contact_form_enabled', models.BooleanField(default=True, help_text='اگر خاموش شود فقط اطلاعات تماس نمایش داده می\u200cشود.', verbose_name='فعال بودن فرم تماس')),
                ('contact_notify_email', models.EmailField(blank=True, help_text='اختیاری. فقط وقتی کار می\u200cکند که ارسال ایمیل (SMTP) در فایل .env تنظیم شده باشد. اگر خالی باشد از «ایمیل رسمی» استفاده می\u200cشود.', max_length=254, verbose_name='ایمیل دریافت اعلان پیام\u200cهای فرم تماس')),
                ('hero_eyebrow', models.CharField(blank=True, default='سازگار صنعت کاسپین · تأسیس ۱۳۹۳', max_length=120, verbose_name='برچسب بالای عنوان بنر')),
                ('hero_title', models.CharField(default='خدمات تخصصی [دریایی، بندری] و پشتیبانی کانتینر', help_text='عبارتی که باید رنگ تأکیدی بگیرد را داخل [ ] بگذارید؛ مثلاً: خدمات تخصصی [دریایی، بندری] و پشتیبانی کانتینر', max_length=200, verbose_name='عنوان بنر اصلی')),
                ('hero_lead', models.TextField(blank=True, default='سازگار صنعت کاسپین؛ ارائه خدمات پیمانکاری، تعمیرات و شست\u200cوشوی کانتینر و سرویس ایاب\u200cوذهاب پرسنل.', verbose_name='متن زیر عنوان بنر')),
                ('hero_image', models.ImageField(blank=True, help_text='اختیاری. اگر خالی باشد تصویر پیش\u200cفرض طراحی نمایش داده می\u200cشود. نسبت پیشنهادی حدود ۴ به ۳.', upload_to=apps.core.upload.UploadTo('site'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر بنر اصلی')),
                ('hero_image_alt', models.CharField(blank=True, help_text='توضیح کوتاه آنچه در عکس بنر دیده می\u200cشود (برای دسترس\u200cپذیری و سئو). با عوض\u200cکردن عکس، این متن را هم به\u200cروز کنید.', max_length=150, verbose_name='متن جایگزین تصویر بنر (alt)')),
                ('cta_title', models.CharField(blank=True, default='همراه در مسیر توسعه', max_length=120, verbose_name='عنوان بنر «ارتباط با ما» (پایین صفحات)')),
                ('cta_text', models.TextField(blank=True, default='ما با تکیه بر دانش فنی، تجربه ارزشمند و تیمی متخصص آماده ارائه بهترین خدمات به مشتریان و همکاران خود هستیم.', verbose_name='متن بنر «ارتباط با ما» (نسخهٔ موبایل)')),
                ('cta_banner_image', models.ImageField(blank=True, help_text='اختیاری. بنر عریض (حدود ۱۵۳۶×۲۶۷). اگر خالی باشد بنر پیش\u200cفرض طراحی نمایش داده می\u200cشود.', upload_to=apps.core.upload.UploadTo('site'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر بنر «ارتباط با ما» (دسکتاپ)')),
                ('home_about_title', models.CharField(default='درباره سازگار صنعت کاسپین', max_length=150, verbose_name='عنوان بخش معرفی در صفحهٔ اصلی')),
                ('home_about_text', models.TextField(blank=True, default='شرکت سازگار صنعت کاسپین (SSC) از سال ۱۳۹۳ در حوزه امور پیمانکاری فعالیت می\u200cکند و دفتر مرکزی آن در بندرعباس است. تمرکز شرکت بر تعمیرات و شست\u200cوشوی انواع کانتینر و سرویس ایاب\u200cوذهاب پرسنل شرکت\u200cهاست.\nما با تکیه بر دانش فنی، تجربه ارزشمند و تیمی متخصص، در حوزه خدمات دریایی، بندری، پشتیبانی کانتینر و پیمانکاری آماده ارائه بهترین خدمات به مشتریان و همکاران خود هستیم.', help_text='هر خط (Enter) یک بند جدا می\u200cشود.', verbose_name='متن معرفی کوتاه در صفحهٔ اصلی')),
                ('home_highlights', models.TextField(blank=True, default='تعمیرات و شست\u200cوشوی انواع کانتینر\nسرویس و ایاب\u200cوذهاب پرسنل شرکت\u200cها\nفعالیت در اسکله شهید رجایی و مناطق ویژه اقتصادی', help_text='هر مورد در یک خط.', verbose_name='نکات برجستهٔ بخش معرفی (تیک\u200cدارها)')),
                ('about_text', models.TextField(blank=True, default='شرکت سازگار صنعت کاسپین با نام اختصاری SSC در سال ۱۳۹۳ تأسیس شده و دفتر مرکزی آن در بندرعباس است. این شرکت در حوزه امور پیمانکاری فعالیت می\u200cکند و خدمات خود را برای شرکت\u200cهای خدمات دریایی و بندری و شرکت\u200cهای کشتیرانی دولتی ارائه می\u200cدهد.\nفعالیت جاری شرکت شامل تعمیرات و شست\u200cوشوی انواع کانتینر و سرویس و ایاب\u200cوذهاب پرسنل شرکت\u200cهاست و محدوده فعالیت آن اسکله شهید رجایی و مناطق ویژه اقتصادی است.\nما با تکیه بر دانش فنی، تجربه ارزشمند و تیمی متخصص، آماده ارائه بهترین خدمات به مشتریان و همکاران خود هستیم.', help_text='هر خط (Enter) یک بند جدا می\u200cشود.', verbose_name='متن صفحهٔ «درباره ما»')),
                ('history_text', models.TextField(blank=True, help_text='اختیاری. پس از دریافت متن از کارفرما؛ اگر خالی باشد این بخش نمایش داده نمی\u200cشود.', verbose_name='تاریخچه و مسیر رشد')),
                ('mission_text', models.TextField(blank=True, help_text='اختیاری. اگر خالی باشد این بخش نمایش داده نمی\u200cشود.', verbose_name='مأموریت شرکت')),
                ('vision_intro', models.CharField(blank=True, default='توسعه فعالیت در قالب یک هلدینگ در حوزه خلیج فارس؛ حوزه\u200cهای زیر جهت\u200cگیری توسعه آتی شرکت\u200cاند.', max_length=300, verbose_name='مقدمهٔ بخش چشم\u200cانداز توسعه')),
                ('vision_note', models.CharField(blank=True, default='این حوزه\u200cها جهت\u200cگیری توسعه آتی شرکت\u200cاند و جزو خدمات جاری محسوب نمی\u200cشوند.', help_text='تا زمانی که کارفرما تأیید نکرده، این حوزه\u200cها را «خدمات جاری» معرفی نکنید.', max_length=300, verbose_name='یادداشت زیر چشم\u200cانداز توسعه')),
                ('services_banner_image', models.ImageField(blank=True, help_text='اختیاری. اگر خالی باشد تصویر پیش\u200cفرض طراحی نمایش داده می\u200cشود.', upload_to=apps.core.upload.UploadTo('site'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر بنر صفحهٔ خدمات')),
                ('footer_text', models.TextField(blank=True, default='سازگار صنعت کاسپین؛ ارائه خدمات پیمانکاری، تعمیرات و شست\u200cوشوی کانتینر و سرویس ایاب\u200cوذهاب پرسنل.', verbose_name='متن معرفی در فوتر')),
                ('default_meta_description', models.CharField(blank=True, default='سازگار صنعت کاسپین (SSC) از سال ۱۳۹۳ در بندرعباس؛ تعمیرات و شست\u200cوشوی انواع کانتینر و سرویس ایاب\u200cوذهاب پرسنل شرکت\u200cها در اسکله شهید رجایی و مناطق ویژه اقتصادی.', max_length=200, verbose_name='توضیحات متای پیش\u200cفرض سایت')),
                ('default_og_image', models.ImageField(blank=True, help_text='اختیاری؛ تصویر پیش\u200cنمایش لینک سایت در شبکه\u200cهای اجتماعی. اگر خالی باشد از لوگو استفاده می\u200cشود.', upload_to=apps.core.upload.UploadTo('site'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر پیش\u200cفرض اشتراک\u200cگذاری (Open Graph)')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')),
            ],
            options={'verbose_name': 'تنظیمات سایت', 'verbose_name_plural': 'تنظیمات سایت'},
        ),
        migrations.CreateModel(
            name='PageSEO',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('meta_title', models.CharField(blank=True, help_text='اختیاری. اگر خالی بماند از عنوان خود صفحه استفاده می\u200cشود. حدود ۶۰ نویسه مناسب است.', max_length=70, verbose_name='عنوان سئو (Meta Title)')),
                ('meta_description', models.CharField(blank=True, help_text='اختیاری. خلاصه\u200cای ۱۲۰ تا ۱۶۰ نویسه\u200cای که در نتایج گوگل نمایش داده می\u200cشود.', max_length=200, verbose_name='توضیحات متا (Meta Description)')),
                ('page', models.CharField(choices=[('home', 'صفحهٔ اصلی'), ('about', 'درباره ما'), ('services', 'خدمات'), ('projects', 'پروژه\u200cها و سوابق کاری'), ('partners', 'مشتریان و همکاران'), ('certificates', 'گواهینامه\u200cها و استانداردها'), ('contact', 'تماس با ما')], max_length=30, unique=True, verbose_name='صفحه')),
                ('og_image', models.ImageField(blank=True, help_text='اختیاری؛ تصویر پیش\u200cنمایش لینک این صفحه در شبکه\u200cهای اجتماعی (پیشنهادی: ۱۲۰۰×۶۳۰).', upload_to=apps.core.upload.UploadTo('seo'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر اشتراک\u200cگذاری (Open Graph)')),
            ],
            options={'ordering': ['id'], 'verbose_name': 'سئوی صفحه', 'verbose_name_plural': 'سئوی صفحات'},
        ),
        migrations.CreateModel(
            name='Advantage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(db_index=True, default=0, help_text='عدد کمتر، بالاتر نمایش داده می\u200cشود.', verbose_name='ترتیب نمایش')),
                ('is_active', models.BooleanField(default=True, verbose_name='نمایش در سایت')),
                ('title', models.CharField(max_length=100, verbose_name='عنوان')),
                ('text', models.CharField(blank=True, max_length=250, verbose_name='توضیح کوتاه')),
                ('icon', models.CharField(choices=[('wrench', 'آچار (تعمیرات)'), ('shower-head', 'دوش (شست\u200cوشو)'), ('droplets', 'قطره (شست\u200cوشو)'), ('bus', 'اتوبوس (ایاب\u200cوذهاب)'), ('container', 'کانتینر'), ('ship', 'کشتی'), ('anchor', 'لنگر'), ('award', 'مدال (کیفیت)'), ('timer', 'تایمر (سرعت)'), ('shield-check', 'سپر (استاندارد)'), ('hard-hat', 'کلاه ایمنی (مهارت)'), ('fuel', 'سوخت (نفت و پتروشیمی)'), ('building-2', 'ساختمان (عمران)'), ('briefcase', 'کیف (پیمانکاری)'), ('circle-check', 'تیک'), ('compass', 'قطب\u200cنما (چشم\u200cانداز)'), ('file-badge', 'مدرک (گواهینامه)')], default='circle-check', max_length=30, verbose_name='آیکن')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'مزیت رقابتی', 'verbose_name_plural': 'مزیت\u200cهای رقابتی'},
        ),
        migrations.CreateModel(
            name='VisionItem',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(db_index=True, default=0, help_text='عدد کمتر، بالاتر نمایش داده می\u200cشود.', verbose_name='ترتیب نمایش')),
                ('is_active', models.BooleanField(default=True, verbose_name='نمایش در سایت')),
                ('title', models.CharField(max_length=200, verbose_name='عنوان')),
                ('icon', models.CharField(choices=[('wrench', 'آچار (تعمیرات)'), ('shower-head', 'دوش (شست\u200cوشو)'), ('droplets', 'قطره (شست\u200cوشو)'), ('bus', 'اتوبوس (ایاب\u200cوذهاب)'), ('container', 'کانتینر'), ('ship', 'کشتی'), ('anchor', 'لنگر'), ('award', 'مدال (کیفیت)'), ('timer', 'تایمر (سرعت)'), ('shield-check', 'سپر (استاندارد)'), ('hard-hat', 'کلاه ایمنی (مهارت)'), ('fuel', 'سوخت (نفت و پتروشیمی)'), ('building-2', 'ساختمان (عمران)'), ('briefcase', 'کیف (پیمانکاری)'), ('circle-check', 'تیک'), ('compass', 'قطب\u200cنما (چشم\u200cانداز)'), ('file-badge', 'مدرک (گواهینامه)')], default='compass', max_length=30, verbose_name='آیکن')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'محور چشم\u200cانداز توسعه', 'verbose_name_plural': 'محورهای چشم\u200cانداز توسعه'},
        ),
    ]
