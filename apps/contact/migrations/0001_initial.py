# Initial migration for the 'contact' app (matches models.py).
# After any later change to models.py, run:  python manage.py makemigrations
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='ContactMessage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, verbose_name='نام و نام خانوادگی')),
                ('company', models.CharField(blank=True, max_length=150, verbose_name='نام شرکت')),
                ('phone', models.CharField(max_length=30, verbose_name='شماره تماس')),
                ('email', models.EmailField(blank=True, max_length=254, verbose_name='ایمیل')),
                ('subject', models.CharField(max_length=200, verbose_name='موضوع')),
                ('message', models.TextField(verbose_name='متن پیام')),
                ('created_at', models.DateTimeField(auto_now_add=True, db_index=True, verbose_name='زمان ارسال')),
                ('status', models.CharField(choices=[('new', 'جدید'), ('reviewed', 'بررسی\u200cشده'), ('answered', 'پاسخ داده\u200cشده')], db_index=True, default='new', max_length=20, verbose_name='وضعیت پیگیری')),
                ('admin_note', models.TextField(blank=True, help_text='فقط برای مدیران؛ در سایت نمایش داده نمی\u200cشود.', verbose_name='یادداشت داخلی')),
            ],
            options={'ordering': ['-created_at', '-id'], 'verbose_name': 'پیام تماس', 'verbose_name_plural': 'پیام\u200cهای تماس'},
        ),
    ]
