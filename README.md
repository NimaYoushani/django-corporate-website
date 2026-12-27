<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0F172A,55:1E40AF,100:0EA5E9&height=180&section=header&text=Django%20Corporate%20Website&fontSize=38&fontColor=FFFFFF&fontAlignY=38&desc=Persian%20RTL%20Content-Managed%20Website&descAlignY=60&descSize=14" alt="Django Corporate Website banner" width="100%" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/Django-Python%20Web%20App-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django" />
  <img src="https://img.shields.io/badge/WhiteNoise-Static%20Files-4B5563?style=for-the-badge" alt="WhiteNoise" />
  <img src="https://img.shields.io/badge/Language-Persian%20%2F%20RTL-0F766E?style=for-the-badge" alt="Persian RTL" />
</p>

# Django Corporate Website

**A Persian, right-to-left corporate website with an admin-managed content system for a marine and port-services company.**

The site brings public-facing company information and content management together, so key pages can be maintained without editing templates for every content change.

<p align="center">
  <img src="docs/home.png" alt="Corporate website home page" width="90%" />
</p>

## ✨ Highlights

- Manage services, projects, partners, certificates, and contact-page content from the admin.
- Configure SEO fields for individual pages.
- Validate and automatically optimise uploaded images.
- Use a responsive Persian / RTL website interface.
- Serve static assets with WhiteNoise.

## 🧰 Technology

- Django
- Pillow for image handling
- WhiteNoise for static files
- HTML, CSS, and JavaScript
- SQLite by default, with a separate MySQL requirements file available

## 🚀 Run locally

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

# Windows Command Prompt
set DJANGO_DEBUG=True

# macOS / Linux
export DJANGO_DEBUG=True

python manage.py migrate
python manage.py seed_initial_data
python manage.py runserver
```

Open the local address printed by Django after the development server starts.

## ⚙️ Configuration

The repository includes an [environment configuration example](.env.example). Review it before deployment and supply your own secret key, allowed hosts, database settings, and HTTPS configuration. Never commit a real .env file, passwords, or production secrets.

For MySQL / MariaDB deployments, review **requirements-mysql.txt** and the deployment documentation before changing the database configuration.

## 📚 Documentation

- [Persian project guide](README_FA.md)
- [cPanel deployment guide (Persian)](docs/01-deploy-cpanel.fa.md)
- [Admin guide (Persian)](docs/02-admin-guide.fa.md)
- [Backup and restore guide (Persian)](docs/03-backup-restore.fa.md)

---

<p align="center"><sub>A maintainable corporate website with content managed through Django.</sub></p>