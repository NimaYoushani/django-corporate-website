# Initial migration for the 'certificates' app (matches models.py).
# After any later change to models.py, run:  python manage.py makemigrations
import apps.core.upload
import apps.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Certificate',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(db_index=True, default=0, help_text='عدد کمتر، بالاتر نمایش داده می\u200cشود.', verbose_name='ترتیب نمایش')),
                ('is_active', models.BooleanField(default=True, verbose_name='نمایش در سایت')),
                ('title', models.CharField(help_text='دقیقاً مطابق خود مدرک. تا زمانی که مدرک معتبر دریافت نشده، چیزی ثبت نکنید.', max_length=150, verbose_name='عنوان مدرک')),
                ('description', models.CharField(blank=True, max_length=300, verbose_name='توضیح کوتاه')),
                ('image', models.ImageField(blank=True, help_text='تصویر اسکن یا عکس مدرک.', upload_to=apps.core.upload.UploadTo('certificates'), validators=[apps.core.validators.validate_image_file], verbose_name='تصویر مدرک')),
                ('file', models.FileField(blank=True, help_text='اختیاری؛ فقط اگر انتشار فایل مجاز است. حداکثر ۱۰ مگابایت.', upload_to=apps.core.upload.UploadTo('certificates'), validators=[apps.core.validators.validate_pdf_file], verbose_name='فایل PDF مدرک')),
                ('valid_until', models.DateField(blank=True, help_text='اختیاری. پس از این تاریخ مدرک به\u200cطور خودکار از سایت برداشته می\u200cشود.', null=True, verbose_name='اعتبار تا (تاریخ میلادی)')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'گواهینامه / استاندارد', 'verbose_name_plural': 'گواهینامه\u200cها و استانداردها'},
        ),
    ]
