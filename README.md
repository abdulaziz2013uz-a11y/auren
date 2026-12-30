# NEXORA-DIGITAL

NEXORA-DIGITAL is a Django project for the AUREN CREATIVE TECHNOLOGIES showcase website. It includes the main marketing site and three demo applications.

## Features

- **AUREN showcase site** (`orders`): services, project case studies, enquiry form and an AI assistant.
- **BELLA** (`bella`): restaurant demo with menu, cart, checkout, reservations and staff dashboard.
- **GRAND PALACE** (`grandpalace`): hotel demo with room list, availability, bookings and staff dashboard.
- **LUXORA** (`luxora`): e-commerce demo with catalog, cart, checkout, customer accounts and staff dashboard.
- **Legacy `store` app**: earlier storefront code, kept on disk for reference.
- **Telegram notifications** (`orders/telegram_notify.py`): sends new enquiries to an admin chat.
- **AI assistant** (`orders/ai_views.py`): uses Google Gemini when `GEMINI_API_KEY` is set.
- **Django admin** at `/admin/`.
- Sitemap and `robots.txt` support.

## Requirements

- Python 3.14 (or a compatible Python 3.12+ version)
- The packages in `requirements.txt`

## Local setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS / Linux
python manage.py migrate
python manage.py seed_showcase
python manage.py runserver
```

The site runs at `http://127.0.0.1:8000/`.

Optional demo seeders:

```bash
python manage.py seed_bella
python manage.py seed_grand_palace
python manage.py seed_luxora
```

## Environment variables

Copy `.env.example` and set the values you need. Never commit `.env`.

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django signing key. Required when `DJANGO_DEBUG=false`. |
| `DJANGO_DEBUG` | `true` for local development, `false` for production. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins for HTTPS sites. |
| `DJANGO_SECURE_COOKIES` | Force secure cookies. Defaults to `true` when DEBUG is off. |
| `DJANGO_SECURE_SSL_REDIRECT` | Redirect HTTP to HTTPS. Defaults to `true` when DEBUG is off. |
| `DJANGO_SECURE_HSTS_SECONDS` | HSTS duration. Defaults to one year when DEBUG is off. |
| `DJANGO_BEHIND_HTTPS_PROXY` | Set to `true` when TLS ends at a reverse proxy. |
| `BOT_TOKEN` | Telegram bot token. |
| `ADMIN_CHAT_ID` | Telegram chat ID for new enquiry notifications. |
| `GEMINI_API_KEY` | API key for the AI assistant. |
| `GEMINI_MODEL` | Gemini model name. |

The Telegram bot code in `config/telegram_bot/` reads its token from `config/telegram_bot/.env` (ignored by Git) or from the process environment.

## Security notes

- `.env` files, local databases, caches and backups are excluded from Git.
- Production requires `DJANGO_SECRET_KEY`; the project refuses to start without it when `DJANGO_DEBUG=false`.
- HTTPS-related settings turn on automatically when DEBUG is off and can be overridden by environment variables.
- Before a public deployment, set `DJANGO_DEBUG=false`, a strong `DJANGO_SECRET_KEY`, real `DJANGO_ALLOWED_HOSTS`, and serve static and media files through a web server.
