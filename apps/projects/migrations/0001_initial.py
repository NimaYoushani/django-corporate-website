# Initial migration for the 'projects' app (matches models.py).
# After any later change to models.py, run:  python manage.py makemigrations
import apps.core.upload
import apps.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [('partners', '0001_initial')]

    operations = [
        migrations.CreateModel(
            name='ProjectCategory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=80, verbose_name='عنوان دسته\u200cبندی')),
                ('slug', models.SlugField(help_text='کوتاه و با حروف لاتین، مثلاً container-repair.', max_length=60, unique=True, verbose_name='نشانی لاتین (Slug)')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'دسته\u200cبندی پروژه', 'verbose_name_plural': 'دسته\u200cبندی\u200cهای پروژه'},
        ),
        migrations.CreateModel(
            name='Project',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(db_index=True, default=0, help_text='عدد کمتر، بالاتر نمایش داده می\u200cشود.', verbose_name='ترتیب نمایش')),
                ('is_active', models.BooleanField(default=True, verbose_name='نمایش در سایت')),
                ('meta_title', models.CharField(blank=True, help_text='اختیاری. اگر خالی بماند از عنوان خود صفحه استفاده می\u200cشود. حدود ۶۰ نویسه مناسب است.', max_length=70, verbose_name='عنوان سئو (Meta Title)')),
                ('meta_description', models.CharField(blank=True, help_text='اختیاری. خلاصه\u200cای ۱۲۰ تا ۱۶۰ نویسه\u200cای که در نتایج گوگل نمایش داده می\u200cشود.', max_length=200, verbose_name='توضیحات متا (Meta Description)')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')),
                ('title', models.CharField(max_length=200, verbose_name='عنوان پروژه / مجموعه')),
                ('slug', models.SlugField(help_text='کوتاه و با حروف لاتین، مثلاً parsian-part. بعد از انتشار تغییر ندهید.', max_length=100, unique=True, verbose_name='نشانی لاتین (Slug)')),
                ('category', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='projects', to='projects.projectcategory', verbose_name='دسته\u200cبندی')),
                ('partner', models.ForeignKey(blank=True, help_text='اختیاری. اگر انتخاب شود و برای پروژه لوگوی جدا ننهاده باشید، لوگوی آن مجموعه نمایش داده می\u200cشود.', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='projects', to='partners.partner', verbose_name='مشتری / همکار مرتبط')),
                ('summary', models.CharField(blank=True, max_length=300, verbose_name='خلاصه (کارت پروژه)')),
                ('description', models.TextField(blank=True, help_text='اختیاری. اگر شرح یا تصویر گالری وجود داشته باشد برای پروژه صفحهٔ جزئیات ساخته می\u200cشود. هر خط (Enter) یک بند جدا می\u200cشود.', verbose_name='شرح پروژه')),
                ('cover_image', models.ImageField(blank=True, help_text='عکس واقعی پروژه (نسبت پیشنهادی ۱۶ به ۹). اگر خالی باشد، لوگو یا نشان پیش\u200cفرض نمایش داده می\u200cشود.', upload_to=apps.core.upload.UploadTo('projects'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر شاخص (عکس پروژه)')),
                ('logo', models.ImageField(blank=True, height_field='logo_height', help_text='اختیاری؛ اگر خالی باشد از لوگوی «مشتری / همکار مرتبط» استفاده می\u200cشود.', upload_to=apps.core.upload.UploadTo('projects'), validators=[apps.core.validators.validate_image_file], verbose_name='لوگوی اختصاصی', width_field='logo_width')),
                ('logo_width', models.PositiveIntegerField(blank=True, editable=False, null=True)),
                ('logo_height', models.PositiveIntegerField(blank=True, editable=False, null=True)),
                ('location', models.CharField(blank=True, help_text='اختیاری.', max_length=120, verbose_name='محل اجرا')),
                ('period', models.CharField(blank=True, help_text='اختیاری؛ متن آزاد، مثلاً: ۱۴۰۲ تا ۱۴۰۴.', max_length=80, verbose_name='بازهٔ زمانی')),
                ('show_on_home', models.BooleanField(default=False, verbose_name='نمایش در صفحهٔ اصلی')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'پروژه / سابقهٔ کاری', 'verbose_name_plural': 'پروژه\u200cها و سوابق کاری'},
        ),
        migrations.CreateModel(
            name='ProjectImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('project', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='images', to='projects.project', verbose_name='پروژه')),
                ('image', models.ImageField(upload_to=apps.core.upload.UploadTo('projects'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر')),
                ('alt_text', models.CharField(blank=True, help_text='توضیح کوتاه تصویر برای دسترس\u200cپذیری و سئو.', max_length=150, verbose_name='متن جایگزین (alt)')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'تصویر پروژه', 'verbose_name_plural': 'تصاویر پروژه'},
        ),
    ]
