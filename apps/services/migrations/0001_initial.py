# Initial migration for the 'services' app (matches models.py).
# After any later change to models.py, run:  python manage.py makemigrations
import apps.core.upload
import apps.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Service',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(db_index=True, default=0, help_text='عدد کمتر، بالاتر نمایش داده می\u200cشود.', verbose_name='ترتیب نمایش')),
                ('is_active', models.BooleanField(default=True, verbose_name='نمایش در سایت')),
                ('meta_title', models.CharField(blank=True, help_text='اختیاری. اگر خالی بماند از عنوان خود صفحه استفاده می\u200cشود. حدود ۶۰ نویسه مناسب است.', max_length=70, verbose_name='عنوان سئو (Meta Title)')),
                ('meta_description', models.CharField(blank=True, help_text='اختیاری. خلاصه\u200cای ۱۲۰ تا ۱۶۰ نویسه\u200cای که در نتایج گوگل نمایش داده می\u200cشود.', max_length=200, verbose_name='توضیحات متا (Meta Description)')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')),
                ('title', models.CharField(max_length=150, verbose_name='عنوان خدمت')),
                ('slug', models.SlugField(help_text='کوتاه و با حروف لاتین، مثلاً container-repair. بعد از انتشار تغییر ندهید.', max_length=100, unique=True, verbose_name='نشانی لاتین (Slug)')),
                ('eyebrow', models.CharField(blank=True, help_text='مثلاً: تعمیرات', max_length=40, verbose_name='برچسب کوچک بالای عنوان')),
                ('chip_label', models.CharField(blank=True, help_text='اختیاری. اگر خالی باشد از عنوان خدمت استفاده می\u200cشود.', max_length=80, verbose_name='عنوان کوتاه (نشان\u200cهای بنر صفحهٔ اصلی)')),
                ('icon', models.CharField(choices=[('wrench', 'آچار (تعمیرات)'), ('shower-head', 'دوش (شست\u200cوشو)'), ('droplets', 'قطره (شست\u200cوشو)'), ('bus', 'اتوبوس (ایاب\u200cوذهاب)'), ('container', 'کانتینر'), ('ship', 'کشتی'), ('anchor', 'لنگر'), ('award', 'مدال (کیفیت)'), ('timer', 'تایمر (سرعت)'), ('shield-check', 'سپر (استاندارد)'), ('hard-hat', 'کلاه ایمنی (مهارت)'), ('fuel', 'سوخت (نفت و پتروشیمی)'), ('building-2', 'ساختمان (عمران)'), ('briefcase', 'کیف (پیمانکاری)'), ('circle-check', 'تیک'), ('compass', 'قطب\u200cنما (چشم\u200cانداز)'), ('file-badge', 'مدرک (گواهینامه)')], default='wrench', max_length=30, verbose_name='آیکن')),
                ('summary', models.CharField(blank=True, help_text='یک یا دو جمله. حروف لاتین (مثل DC یا Open Top) خودکار درست نمایش داده می\u200cشوند.', max_length=300, verbose_name='خلاصه (کارت صفحهٔ اصلی)')),
                ('description', models.TextField(blank=True, help_text='هر خط (Enter) یک بند جدا می\u200cشود.', verbose_name='توضیح (صفحهٔ خدمات)')),
                ('sub_label', models.CharField(blank=True, help_text='مثلاً: انواع کانتینر تحت پوشش. فهرست از «موارد فهرست خدمت» پایین همین صفحه ساخته می\u200cشود.', max_length=80, verbose_name='عنوان فهرست زیر توضیح')),
                ('details', models.TextField(blank=True, help_text='اختیاری. فقط اگر این بخش پر شود، برای خدمت یک صفحهٔ جزئیات مستقل ساخته می\u200cشود. هر خط (Enter) یک بند جدا می\u200cشود. متن را از کارفرما دریافت کنید؛ چیزی از خودتان ننویسید.', verbose_name='شرح کامل (صفحهٔ جزئیات)')),
                ('image', models.ImageField(blank=True, help_text='نسبت پیشنهادی ۱۶ به ۹ (مثلاً ۹۶۰×۵۴۰).', upload_to=apps.core.upload.UploadTo('services'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر شاخص')),
                ('banner_image', models.ImageField(blank=True, help_text='اختیاری. اگر خالی باشد در صفحهٔ خدمات هم از «تصویر شاخص» استفاده می\u200cشود.', upload_to=apps.core.upload.UploadTo('services'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر عریض صفحهٔ خدمات')),
                ('image_alt', models.CharField(blank=True, help_text='توضیح کوتاه تصویر برای دسترس\u200cپذیری و سئو. اگر خالی باشد عنوان خدمت استفاده می\u200cشود.', max_length=150, verbose_name='متن جایگزین تصویر (alt)')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'خدمت', 'verbose_name_plural': 'خدمات'},
        ),
        migrations.CreateModel(
            name='ServiceChip',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('service', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='chips', to='services.service', verbose_name='خدمت')),
                ('text', models.CharField(max_length=100, verbose_name='عنوان')),
                ('latin_text', models.CharField(blank=True, help_text='مثلاً: Dry · DC', max_length=60, verbose_name='نام لاتین / اختصار')),
                ('icon', models.CharField(blank=True, choices=[('wrench', 'آچار (تعمیرات)'), ('shower-head', 'دوش (شست\u200cوشو)'), ('droplets', 'قطره (شست\u200cوشو)'), ('bus', 'اتوبوس (ایاب\u200cوذهاب)'), ('container', 'کانتینر'), ('ship', 'کشتی'), ('anchor', 'لنگر'), ('award', 'مدال (کیفیت)'), ('timer', 'تایمر (سرعت)'), ('shield-check', 'سپر (استاندارد)'), ('hard-hat', 'کلاه ایمنی (مهارت)'), ('fuel', 'سوخت (نفت و پتروشیمی)'), ('building-2', 'ساختمان (عمران)'), ('briefcase', 'کیف (پیمانکاری)'), ('circle-check', 'تیک'), ('compass', 'قطب\u200cنما (چشم\u200cانداز)'), ('file-badge', 'مدرک (گواهینامه)')], max_length=30, verbose_name='آیکن')),
                ('show_on_home', models.BooleanField(default=False, help_text='فقط برای انواع کانتینر تأییدشده روشن شود.', verbose_name='نمایش در بخش «انواع کانتینر» صفحهٔ اصلی')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'مورد فهرست خدمت', 'verbose_name_plural': 'موارد فهرست خدمت'},
        ),
        migrations.CreateModel(
            name='ServiceFeature',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(db_index=True, default=0, help_text='عدد کمتر، بالاتر نمایش داده می\u200cشود.', verbose_name='ترتیب نمایش')),
                ('is_active', models.BooleanField(default=True, verbose_name='نمایش در سایت')),
                ('title', models.CharField(max_length=120, verbose_name='عنوان')),
                ('icon', models.CharField(choices=[('wrench', 'آچار (تعمیرات)'), ('shower-head', 'دوش (شست\u200cوشو)'), ('droplets', 'قطره (شست\u200cوشو)'), ('bus', 'اتوبوس (ایاب\u200cوذهاب)'), ('container', 'کانتینر'), ('ship', 'کشتی'), ('anchor', 'لنگر'), ('award', 'مدال (کیفیت)'), ('timer', 'تایمر (سرعت)'), ('shield-check', 'سپر (استاندارد)'), ('hard-hat', 'کلاه ایمنی (مهارت)'), ('fuel', 'سوخت (نفت و پتروشیمی)'), ('building-2', 'ساختمان (عمران)'), ('briefcase', 'کیف (پیمانکاری)'), ('circle-check', 'تیک'), ('compass', 'قطب\u200cنما (چشم\u200cانداز)'), ('file-badge', 'مدرک (گواهینامه)')], default='circle-check', max_length=30, verbose_name='آیکن')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'نکتهٔ برجستهٔ صفحهٔ خدمات', 'verbose_name_plural': 'نکات برجستهٔ صفحهٔ خدمات'},
        ),
    ]
