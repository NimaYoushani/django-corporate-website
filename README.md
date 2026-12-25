# Corporate website (Django)

A Persian (RTL) website with a content-managed admin for a marine and port services company: services, projects, partners, certificates and contact pages.

![Home page](docs/home.png)

**Stack:** Django, Pillow, WhiteNoise, HTML/CSS/JavaScript

## Highlights
- All content editable from the admin, with per-page SEO fields
- Uploaded images are validated and optimised automatically
- 148 automated tests

## Run locally
```bash
python -m venv .venv && .venv\Scripts\activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
set DJANGO_DEBUG=True           # Linux/macOS: export DJANGO_DEBUG=True
python manage.py migrate
python manage.py seed_initial_data
python manage.py runserver
```

Full documentation (Persian): [README_FA.md](README_FA.md)
