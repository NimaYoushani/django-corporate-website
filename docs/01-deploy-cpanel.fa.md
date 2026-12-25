# راهنمای نصب روی هاست پایتونی cPanel

این راهنما قدم‌به‌قدم نشان می‌دهد چطور بک‌اند Django وب‌سایت «سازگار صنعت کاسپین» را روی هاست cPanel (بخش **Setup Python App**) راه بیندازید. اگر ترمینال (SSH) ندارید، مسیر جایگزین در هر مرحله آمده است.

در نمونه‌ها این نام‌ها را با مقدار واقعی خودتان عوض کنید:

| نام در راهنما | معنی |
|---|---|
| `CPANEL_USER` | نام کاربری cPanel (مثلاً `sscaspia`) |
| `sscaspian` | نام پوشهٔ برنامه (Application root) |
| `3.11` | نسخهٔ Python که برای برنامه انتخاب می‌کنید |

> **نکته:** آنچه در این راهنما از رابط cPanel آمده با نسخه‌های رایج «Setup Python App» (Python Selector) هماهنگ است؛ ظاهر دکمه‌ها در هاست شما ممکن است کمی فرق کند.

---

## ۰. پیش از شروع

1. در cPanel باید گزینهٔ **Setup Python App** وجود داشته باشد. اگر نیست، از پشتیبانی هاست بخواهید «Python Selector» را فعال کنند.
2. دامنه روی هاست اضافه شده و به آن اشاره می‌کند.
3. فایل ZIP پروژه (`sscaspian-django.zip`) را دارید.
4. (اختیاری ولی مفید) دسترسی ترمینال: در cPanel بخش **Terminal** یا SSH.

### انتخاب نسخهٔ Python و پایگاه داده

| وضعیت هاست | پیشنهاد |
|---|---|
| Python ‏3.10 یا بالاتر | Django 5.2 (به‌صورت خودکار با `pip install -r requirements.txt` نصب می‌شود) |
| فقط Python ‏3.8 یا 3.9 | Django 4.2 (pip خودکار آن را انتخاب می‌کند)؛ **توجه:** پشتیبانی امنیتی Django 4.2 در آوریل ۲۰۲۶ (فروردین ۱۴۰۵) تمام شده است. اگر ممکن است از پشتیبانی هاست بخواهید Python ‏3.10 یا بالاتر را فعال کنند |
| SQLite با نسخهٔ ‏3.31 یا بالاتر (Django 5.2) / ‏3.21 یا بالاتر (Django 4.2) | می‌توانید با SQLite شروع کنید (پیش‌فرض) |
| SQLite قدیمی یا خطای «SQLite … or later is required» | از MySQL/MariaDB استفاده کنید |
| MySQL/MariaDB | MySQL ‏8.0 یا بالاتر؛ MariaDB ‏10.5 یا بالاتر برای Django 5.2 و ‏10.4 یا بالاتر برای Django 4.2 |

برای سایت معرفی شرکت با ترافیک معمولی، SQLite کاملاً کافی است و نصب را ساده‌تر می‌کند. اگر هاست شما MySQL/MariaDB جدید دارد و ترجیح می‌دهید، از آن استفاده کنید (مرحلهٔ ۴).

---

## ۱. ساخت برنامه در Setup Python App

1. cPanel ← **Setup Python App** ← **Create Application**.
2. فیلدها را این‌طور پر کنید:
   - **Python version**: جدیدترین نسخهٔ موجود (ترجیحاً 3.10 یا بالاتر).
   - **Application root**: `sscaspian` (پوشه‌ای در Home، **نه** داخل `public_html`).
   - **Application URL**: دامنهٔ سایت (مثلاً `sscaspian.com`) و مسیر را خالی بگذارید.
   - **Application startup file**: `passenger_wsgi.py`
   - **Application Entry point**: `application`
3. **Create** را بزنید. cPanel پوشهٔ برنامه و یک محیط مجازی (virtualenv) می‌سازد.
4. بالای صفحهٔ برنامه یک دستور شبیه این نشان داده می‌شود؛ آن را کپی کنید (برای ترمینال لازم می‌شود):

```bash
source /home/CPANEL_USER/virtualenv/sscaspian/3.11/bin/activate && cd /home/CPANEL_USER/sscaspian
```

---

## ۲. آپلود فایل‌های پروژه

1. cPanel ← **File Manager** ← وارد پوشهٔ `sscaspian` (Application root) شوید.
2. **Upload** ← فایل `sscaspian-django.zip` را بارگذاری کنید.
3. روی ZIP راست‌کلیک ← **Extract**. اگر پرسید فایل‌های موجود را جایگزین کند، بله بزنید (فایل نمونهٔ `passenger_wsgi.py` که cPanel ساخته باید با فایل پروژه عوض شود).
4. مطمئن شوید `manage.py` و `passenger_wsgi.py` **مستقیماً** داخل `sscaspian` هستند، نه داخل یک پوشهٔ تودرتو.
5. فایل ZIP را پس از Extract حذف کنید.

> فایل‌هایی که نامشان با نقطه شروع می‌شود (`.env.example`، `.gitignore`) در File Manager پنهان‌اند. از **Settings** (بالا-راست File Manager) گزینهٔ **Show Hidden Files (dotfiles)** را فعال کنید.

---

## ۳. (اگر MySQL می‌خواهید) ساخت پایگاه داده

اگر با SQLite شروع می‌کنید این مرحله را رد کنید.

1. cPanel ← **MySQL® Database Wizard**.
2. یک پایگاه داده بسازید (مثلاً `CPANEL_USER_ssc`)، یک کاربر با رمز قوی بسازید و **همهٔ دسترسی‌ها (ALL PRIVILEGES)** را بدهید.
3. نام پایگاه داده، نام کاربر و رمز را برای مرحلهٔ بعد یادداشت کنید. در cPanel نام‌ها پیشوند نام کاربری دارند (مثلاً `CPANEL_USER_ssc`).

---

## ۴. ساخت فایل `.env`

تنظیمات حساس (کلید امنیتی، رمزها، آدرس‌ها) در فایل `.env` کنار `manage.py` نگه‌داری می‌شود. این فایل هرگز نباید در `public_html` یا جای عمومی قرار بگیرد.

1. در File Manager فایل `.env.example` را **Copy** کنید و نام کپی را `.env` بگذارید.
2. `.env` را **Edit** کنید و مقادیر را بنویسید. حداقل این‌ها لازم است:

```ini
DJANGO_SECRET_KEY=یک-رشتهٔ-تصادفی-بلند-لاتین
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=sscaspian.com,www.sscaspian.com
SITE_URL=https://sscaspian.com
DB_ENGINE=sqlite
DJANGO_HTTPS=True
```

- **`DJANGO_SECRET_KEY`**: رشتهٔ تصادفی حداقل ۵۰ نویسه؛ فقط حروف لاتین، عدد و `-` و `_`. اگر ترمینال دارید:

  ```bash
  python -c "import secrets; print(secrets.token_urlsafe(64))"
  ```

  بدون ترمینال می‌توانید روی کامپیوتر خودتان همین دستور را بزنید، یا از یک سازندهٔ رمز تصادفی معتبر استفاده کنید. این مقدار را به کسی ندهید و تغییرش ندهید (تغییر آن همهٔ نشست‌های ورود را باطل می‌کند).
- **`DJANGO_DEBUG`**: روی سایت نهایی همیشه `False`.
- **`DJANGO_ALLOWED_HOSTS`**: دامنه‌ها را با ویرگول بنویسید (با و بدون `www`). اگر دامنهٔ دیگری هم دارید اضافه کنید.
- **`SITE_URL`**: آدرس کامل سایت، با `https://` و بدون `/` در انتها. در `canonical`، نقشهٔ سایت (sitemap) و Open Graph استفاده می‌شود.
- **`DJANGO_HTTPS`**: وقتی SSL روی دامنه فعال است `True` باشد. اگر هنوز سایت با `http` باز می‌شود، **موقتاً** `False` بگذارید، وگرنه ورود به پنل مدیریت (به‌خاطر کوکی امن) کار نمی‌کند.

### اگر MySQL/MariaDB دارید

```ini
DB_ENGINE=mysql
DB_NAME=CPANEL_USER_ssc
DB_USER=CPANEL_USER_sscuser
DB_PASSWORD=رمز-کاربر-پایگاه-داده
DB_HOST=localhost
DB_PORT=3306
```

### اگر می‌خواهید سایت را پیش از دامنهٔ اصلی آزمایش کنید

روی یک زیردامنه (مثلاً `test.sscaspian.com`) نصب کنید و در `.env` بگذارید:

```ini
DJANGO_ALLOWED_HOSTS=test.sscaspian.com
SITE_URL=https://test.sscaspian.com
DJANGO_BLOCK_ROBOTS=True
```

`DJANGO_BLOCK_ROBOTS=True` موتورهای جست‌وجو را مسدود می‌کند تا نسخهٔ آزمایشی ایندکس نشود؛ هنگام انتشار نهایی `False` کنید.

> فهرست کامل متغیرها با توضیح در فایل `.env.example` هست. اگر ترجیح می‌دهید، متغیرها را می‌توانید از بخش **Environment variables** صفحهٔ Setup Python App هم وارد کنید؛ مقدار آنجا بر `.env` اولویت دارد.

---

## ۵. نصب وابستگی‌ها

### روش الف: از رابط cPanel (بدون ترمینال)

1. در صفحهٔ برنامه، بخش **Configuration files** ← فایل `requirements.txt` را اضافه کنید (اگر پیش‌فرض نبود، آدرسش `requirements.txt` است).
2. **Run Pip Install** را بزنید و صبر کنید تا پایان نصب نمایش داده شود.
3. برای MySQL همین کار را برای `requirements-mysql.txt` تکرار کنید.

### روش ب: با ترمینال

```bash
source /home/CPANEL_USER/virtualenv/sscaspian/3.11/bin/activate && cd /home/CPANEL_USER/sscaspian
pip install -r requirements.txt
# فقط اگر MySQL/MariaDB می‌خواهید:
pip install -r requirements-mysql.txt
```

اگر نصب `mysqlclient` خطا داد (روی بعضی هاست‌ها کامپایل ممکن نیست)، فایل `requirements-mysql.txt` را باز کنید، خط `mysqlclient` را حذف و خط `PyMySQL>=1.1` را فعال کنید، سپس دوباره نصب کنید. پروژه خودکار از PyMySQL استفاده می‌کند.

---

## ۶. ساخت جدول‌ها، فایل‌های static و داده‌های اولیه

### روش الف: با ترمینال (پیشنهادی)

```bash
cd /home/CPANEL_USER/sscaspian
python manage.py check
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_initial_data
python manage.py createsuperuser
```

- `check` باید «no issues» بدهد. اگر خطای تنظیمات داد (مثلاً کلید امنیتی)، `.env` را اصلاح کنید.
- `seed_initial_data` محتوای اولیهٔ سایت را از روی طراحی تأییدشده می‌سازد (خدمات، مشتریان و لوگوها، پروژه‌ها، سئوی صفحات و …). ویرایش‌های شما را بازنویسی نمی‌کند، اما مواردی را که خودتان حذف کرده‌اید دوباره می‌سازد؛ پس آن را فقط هنگام نصب اجرا کنید (و در به‌روزرسانی‌ها یا بازیابی پشتیبان اجرا نکنید). با `--no-images` تصاویر نمونه بارگذاری نمی‌شوند.
- `createsuperuser`: نام کاربری و یک رمز قوی (حداقل ۱۰ نویسه) برای مدیر بگذارید.

### روش ب: بدون ترمینال (فقط با رابط cPanel)

1. در `.env` این سه خط را (موقتاً) اضافه کنید:

   ```ini
   DJANGO_SUPERUSER_USERNAME=admin
   DJANGO_SUPERUSER_EMAIL=you@example.com
   DJANGO_SUPERUSER_PASSWORD=یک-رمز-قوی
   ```

2. در صفحهٔ Setup Python App بخش **Execute python script** (دکمهٔ **Run Script**) را باز کنید، `setup_site.py` را وارد کنید و اجرا کنید. اگر هاست شما این بخش را ندارد، از روش الف استفاده کنید.
3. این اسکریپت به ترتیب `migrate`، `collectstatic`، `seed_initial_data` و ساخت مدیر را انجام می‌دهد و خروجی هر مرحله را چاپ می‌کند. اجرای دوبارهٔ آن بی‌خطر است: داده‌های اولیه فقط وقتی بارگذاری می‌شوند که سایت هنوز هیچ خدمت، مشتری یا پروژه‌ای ندارد؛ در اجراهای بعدی فقط جدول‌ها و فایل‌های static به‌روز می‌شود. (پیش از بازیابی پشتیبان آن را اجرا نکنید؛ `03-backup-restore.fa.md`.)
4. **پس از اولین اجرای موفق، سه خط `DJANGO_SUPERUSER_*` (به‌ویژه رمز) را از `.env` پاک کنید.**

---

## ۷. راه‌اندازی و بررسی

1. در صفحهٔ Setup Python App دکمهٔ **Restart** را بزنید.
2. آدرس‌های زیر را باز کنید:
   - `https://sscaspian.com/` — صفحهٔ اصلی
   - `https://sscaspian.com/admin/` — پنل مدیریت (با کاربری که ساختید وارد شوید)
   - `https://sscaspian.com/robots.txt` و `https://sscaspian.com/sitemap.xml`
3. در پنل مدیریت یک پیام آزمایشی از فرم صفحهٔ «تماس» ارسال کنید و ببینید در **پیام‌های تماس** ثبت شده است.

اگر هر مرحله خطا داد، بخش «عیب‌یابی» پایین را ببینید.

---

## ۸. فایل‌های static و media

**حالت پیش‌فرض (بدون تنظیم اضافه):** فایل‌های ظاهر سایت (CSS، JS، فونت) توسط WhiteNoise و تصاویر بارگذاری‌شده از پنل توسط خود Django سرو می‌شوند. برای یک سایت معرفی شرکت کافی و ساده‌ترین حالت است.

**حالت سریع‌تر (اختیاری):** Apache فایل‌ها را مستقیم سرو کند. در `.env`:

```ini
STATIC_ROOT=/home/CPANEL_USER/public_html/static
MEDIA_ROOT=/home/CPANEL_USER/public_html/media
DJANGO_SERVE_MEDIA=False
```

سپس `python manage.py collectstatic --noinput` را اجرا کنید و Restart بزنید. (اگر قبلاً تصویری بارگذاری کرده‌اید، پوشهٔ `media` قدیمی را به مسیر جدید منتقل کنید.)

**حتماً بررسی کنید:** یک تصویر بارگذاری‌شده را مستقیم باز کنید (مثلاً `https://sscaspian.com/media/...`). اگر باز نشد، `DJANGO_SERVE_MEDIA=False` را از `.env` حذف کنید تا Django دوباره تصاویر را سرو کند.

> هر وقت فایل‌های `static/` پروژه (CSS/JS) را تغییر دادید، `collectstatic` را دوباره اجرا کنید.

---

## ۹. دامنه و SSL

1. در cPanel ← **SSL/TLS Status** ← **Run AutoSSL** تا برای دامنه و `www` گواهی رایگان صادر شود.
2. وقتی `https://` بدون هشدار باز می‌شود:
   - `.env`: `DJANGO_HTTPS=True` و `SITE_URL=https://...`
   - در cPanel ← **Domains** گزینهٔ **Force HTTPS Redirect** را روشن کنید (یا در `.env` مقدار `DJANGO_SSL_REDIRECT=True` بگذارید؛ نیازی به هر دو نیست).
   - HSTS را بعد از اطمینان کامل از درست‌بودن HTTPS و با مقدار کم شروع کنید: `DJANGO_HSTS_SECONDS=3600` و بعداً `31536000`.
3. اگر پس از فعال‌کردن HTTPS در پنل مدیریت خطای CSRF دیدید، `SITE_URL` و `DJANGO_ALLOWED_HOSTS` را بررسی کنید؛ و فقط اگر هاست پشت پروکسی است و Django آدرس را `http` می‌بیند، `DJANGO_TRUST_PROXY_SSL=True` بگذارید.

---

## ۱۰. ایمیل اطلاع‌رسانی فرم تماس (اختیاری)

پیام‌های فرم همیشه در پنل مدیریت ذخیره می‌شوند. اگر بخواهید برای هر پیام جدید ایمیل هم بیاید، مشخصات SMTP را در `.env` وارد کنید (نمونه در `.env.example`):

```ini
EMAIL_HOST=mail.sscaspian.com
EMAIL_PORT=587
EMAIL_HOST_USER=no-reply@sscaspian.com
EMAIL_HOST_PASSWORD=رمز-ایمیل
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=no-reply@sscaspian.com
CONTACT_NOTIFY_EMAIL=info@sscaspian.com
```

تا وقتی `EMAIL_HOST` خالی باشد هیچ ایمیلی ارسال نمی‌شود. اگر `CONTACT_NOTIFY_EMAIL` خالی باشد، گیرنده ایمیل ثبت‌شده در «تنظیمات سایت» است. خطای ایمیل هرگز مانع ثبت پیام نمی‌شود.

---

## ۱۱. به‌روزرسانی سایت

1. ابتدا پشتیبان بگیرید (راهنمای `03-backup-restore.fa.md`).
2. فایل‌های جدید را روی فایل‌های قبلی آپلود کنید؛ فایل‌های `.env`، `db.sqlite3` و پوشه‌های `media/` و `backups/` را حذف یا جایگزین نکنید.
3. اگر `requirements.txt` تغییر کرده، دوباره **Run Pip Install** (یا `pip install -r requirements.txt`).
4. دستورها:

   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```

5. **Restart** برنامه.

بدون ترمینال: به‌جای دستورهای مرحلهٔ ۴، در Setup Python App همان `setup_site.py` را دوباره با **Run Script** اجرا کنید (به محتوای سایت دست نمی‌زند) و بعد Restart بزنید.

> ویرایش متن‌ها و تصاویر از پنل مدیریت انجام می‌شود؛ برای آن‌ها نیازی به آپلود دوباره یا Restart نیست. فایل `apps/core/defaults.py` را بعد از نصب ویرایش نکنید: مقدارهای آن فقط هنگام ساخت اولیه استفاده می‌شوند و بعدازآن باید از پنل مدیریت تغییر کنند.

---

## ۱۲. عیب‌یابی

| نشانه | علت محتمل | راه‌حل |
|---|---|---|
| صفحهٔ «Internal Server Error» یا خطای Passenger | خطا در تنظیمات یا وابستگی نصب‌نشده | فایل `logs/django.log` در پوشهٔ برنامه و بخش **Errors** در cPanel را ببینید؛ سپس `python manage.py check` را در ترمینال اجرا کنید |
| `DJANGO_SECRET_KEY تنظیم نشده است` | `.env` نیست، نامش درست نیست یا کلید خالی است | فایل باید دقیقاً `.env` و کنار `manage.py` باشد؛ مقدار کلید را بنویسید |
| صفحهٔ «Bad Request (400)» | دامنه در `DJANGO_ALLOWED_HOSTS` نیست | دامنه‌ها را (با و بدون `www`) به `DJANGO_ALLOWED_HOSTS` اضافه کنید و Restart بزنید |
| پنل مدیریت بدون ظاهر (بی‌استایل) | `collectstatic` اجرا نشده یا Restart نشده | `python manage.py collectstatic --noinput` و Restart |
| «CSRF verification failed» هنگام ورود یا ارسال فرم | سایت با `http` باز می‌شود ولی `DJANGO_HTTPS=True` است، یا دامنه با `SITE_URL`/`ALLOWED_HOSTS` نمی‌خواند | اگر SSL ندارید موقتاً `DJANGO_HTTPS=False`؛ وگرنه `SITE_URL` و `DJANGO_ALLOWED_HOSTS` را اصلاح کنید |
| `no such table` یا `Table doesn't exist` | `migrate` اجرا نشده | `python manage.py migrate` |
| `SQLite 3.xx or later is required` | SQLite هاست قدیمی است | به MySQL/MariaDB بروید (`DB_ENGINE=mysql`) یا از پشتیبانی هاست بخواهید SQLite را به‌روز کنند |
| نصب `mysqlclient` شکست می‌خورد | امکان کامپایل روی هاست نیست | به‌جای آن `PyMySQL` را نصب کنید (توضیح مرحلهٔ ۵) |
| تصاویر بارگذاری‌شده نمایش داده نمی‌شود (۴۰۴) | `MEDIA_ROOT` عوض شده ولی فایل‌ها جابه‌جا نشده‌اند، یا `DJANGO_SERVE_MEDIA=False` بدون سرو توسط Apache | تنظیمات مرحلهٔ ۸ را با هم بسنجید؛ پیش‌فرض‌ها را برگردانید |
| `Permission denied` هنگام بارگذاری تصویر یا ثبت لاگ | مالکیت/دسترسی پوشه‌ها | پوشه‌های `media`، `cache` و `logs` باید برای کاربر cPanel قابل نوشتن باشند (معمولاً `755`) |
| تغییر فایل‌ها اعمال نمی‌شود | برنامه Restart نشده | دکمهٔ **Restart**، یا با ترمینال: `mkdir -p tmp && touch tmp/restart.txt` |
| پیام فرم ثبت می‌شود ولی ایمیل نمی‌آید | SMTP تنظیم نشده یا اشتباه است | مقدارهای `EMAIL_*` را بسنجید؛ جزئیات خطا در `logs/django.log` است |

اگر مشکل در جدول نبود، آخرین خطوط `logs/django.log` و پیام کامل خطا را نگه دارید؛ برای بررسی لازم است.

---

## ۱۳. چک‌لیست پیش از انتشار نهایی

- [ ] `DJANGO_DEBUG=False` و `DJANGO_SECRET_KEY` یکتا و محرمانه است.
- [ ] `DJANGO_BLOCK_ROBOTS=False` (برای سایت اصلی) و `robots.txt` و `sitemap.xml` درست باز می‌شوند.
- [ ] SSL فعال است؛ `DJANGO_HTTPS=True` و `SITE_URL` با `https://`.
- [ ] (اختیاری) `python manage.py check --deploy` را اجرا کرده‌اید و هشدارهای آن را سنجیده‌اید (مثلاً HSTS که عمداً کم یا خاموش است).
- [ ] رمز مدیر قوی است؛ متغیرهای `DJANGO_SUPERUSER_*` از `.env` پاک شده‌اند.
- [ ] (پیشنهاد) `DJANGO_ADMIN_URL` را از `admin/` به یک آدرس غیرقابل‌حدس مانند `panel-x7k2/` تغییر داده‌اید.
- [ ] همهٔ اطلاعات و محتوای سایت را کارفرما تأیید کرده است (نام و لوگوی مشتریان، پروژه‌ها، تلفن و نشانی، شماره ثبت، گواهینامه‌ها؛ فهرست در `README.md`).
- [ ] پشتیبان‌گیری خودکار (Cron) تنظیم و یک‌بار بازیابی آزمایشی انجام شده است (`03-backup-restore.fa.md`).
- [ ] سایت در گوشی و رایانه، صفحه‌به‌صفحه کنترل شده است؛ فرم تماس یک‌بار با پیام واقعی آزمایش شده است.
- [ ] نقشهٔ سایت (`/sitemap.xml`) را در Google Search Console ثبت کرده‌اید.
