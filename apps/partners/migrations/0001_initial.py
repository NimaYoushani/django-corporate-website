# Initial migration for the 'partners' app (matches models.py).
# After any later change to models.py, run:  python manage.py makemigrations
import apps.core.upload
import apps.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Partner',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(db_index=True, default=0, help_text='عدد کمتر، بالاتر نمایش داده می\u200cشود.', verbose_name='ترتیب نمایش')),
                ('is_active', models.BooleanField(default=True, verbose_name='نمایش در سایت')),
                ('name', models.CharField(max_length=150, verbose_name='نام مجموعه')),
                ('logo', models.ImageField(blank=True, height_field='logo_height', help_text='نسخهٔ باکیفیت (ترجیحاً PNG شفاف). اگر لوگو ندارید خالی بگذارید تا فقط نام نمایش داده شود.', upload_to=apps.core.upload.UploadTo('partners'), validators=[apps.core.validators.validate_image_file], verbose_name='لوگو', width_field='logo_width')),
                ('logo_width', models.PositiveIntegerField(blank=True, editable=False, null=True)),
                ('logo_height', models.PositiveIntegerField(blank=True, editable=False, null=True)),
                ('kind', models.CharField(blank=True, choices=[('customer', 'مشتری'), ('partner', 'همکار'), ('other', 'سایر')], help_text='اختیاری. فقط پس از تأیید کارفرما پر شود؛ اگر پر شود زیر نام نمایش داده می\u200cشود.', max_length=20, verbose_name='نوع رابطه')),
                ('website', models.URLField(blank=True, help_text='اختیاری؛ فقط اگر ارائه و تأیید شده باشد.', max_length=300, verbose_name='وب\u200cسایت')),
                ('show_on_home', models.BooleanField(default=True, verbose_name='نمایش در صفحهٔ اصلی')),
            ],
            options={'ordering': ['order', 'id'], 'verbose_name': 'مشتری / همکار', 'verbose_name_plural': 'مشتریان و همکاران'},
        ),
    ]
