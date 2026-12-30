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
| `DATABASE_URL` | Database connection URL. When set it overrides SQLite. Required in production (`DJANGO_DEBUG=false`). |
| `DATABASE_SSL_REQUIRE` | Force `sslmode=require` on non-SQLite URLs. Defaults to `true` when `DJANGO_DEBUG=false`. |
| `DATABASE_CONN_MAX_AGE` | Persistent DB connection lifetime in seconds (default `600`). |
| `DATABASE_CONNECT_TIMEOUT` | Non-SQLite connection timeout in seconds (default `10`). |
| `DJANGO_MEDIA_ROOT` | Optional media directory override. Defaults to `./media` (repository checkout). |
| `BOT_TOKEN` | Telegram bot token. |
| `ADMIN_CHAT_ID` | Telegram chat ID for new enquiry notifications. |
| `GEMINI_API_KEY` | API key for the AI assistant. |
| `GEMINI_MODEL` | Gemini model name. |

The Telegram bot code in `config/telegram_bot/` reads its token from `config/telegram_bot/.env` (ignored by Git) or from the process environment.

## Security notes

- `.env` files, local databases, caches and backups are excluded from Git.
- Production requires `DJANGO_SECRET_KEY`; the project refuses to start without it when `DJANGO_DEBUG=false`.
- HTTPS-related settings turn on automatically when DEBUG is off and can be overridden by environment variables.
- Before a public deployment, set `DJANGO_DEBUG=false`, a strong `DJANGO_SECRET_KEY`, real `DJANGO_ALLOWED_HOSTS`, and configure `DATABASE_URL` (see the Render deployment guide below).

## Deploying to Render

The project is configured for Render using Gunicorn (WSGI), WhiteNoise (static files) and PostgreSQL via `DATABASE_URL` (`dj-database-url` + `psycopg` 3). Nothing is deployed automatically by this repository.

### 1. Create a Render PostgreSQL database

1. In the Render Dashboard click **New → PostgreSQL**.
2. Choose a plan and region (pick the same region you will use for the web service so they can use the private network).
3. Once created, open the database's **Info** page and find **Internal Database URL** and **External Database URL**.
   - The web service on Render uses the **Internal Database URL** (or a linked database environment variable).
   - You only need the External URL for one-off commands from your own computer (such as `createsuperuser`). Never commit either URL to Git.

Plan notes (see [Render Postgres pricing/limits](https://render.com/docs/free) for current details):
- **Free Postgres** provides 1 GB storage, expires **30 days** after creation (with a 14-day grace period before deletion) and has **no automated backups**. Use a paid Postgres plan for anything you care about keeping.
- Paid Postgres instances include backups and do not expire.

### 2. Create the Render Web Service

1. Click **New → Web Service**, connect your GitHub repository and select the branch to deploy.
2. Configure the service:
   - **Runtime / Language:** Python 3
   - **Root Directory:** leave blank (repository root, where `manage.py` and `build.sh` live).
   - **Python version:** pinned by `.python-version` (`3.14.3`); override with the `PYTHON_VERSION` env var if needed.
   - **Build Command:**
     ```bash
     ./build.sh
     ```
     If the executable bit were ever lost in your Git history, `bash build.sh` works identically (`build.sh` is tracked as mode `100755` and `.gitattributes` enforces LF line endings).
   - **Start Command:**
     ```bash
     gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-10000} --workers ${WEB_CONCURRENCY:-2} --timeout 60 --access-logfile - --error-logfile -
     ```
     - Binds `0.0.0.0` on Render's `PORT` (fallback `10000`), never `runserver`.
     - `--workers ${WEB_CONCURRENCY:-2}` keeps memory and database connection counts small (suitable for small/Free instances). Each sync worker opens at most one DB connection at a time.
     - `--timeout 60` gives enough headroom above the Gemini provider timeout (20s) and Telegram HTTP timeout (15s) plus order persistence overhead.
     - Access and error logs go to stdout/stderr so they appear in Render's log stream (application loggers also write to the console via `LOGGING`).

### 3. Environment variables on Render

Set these in **Web Service → Environment**. Placeholders below must be replaced inside Render only — never put real secrets in source code, `.env.example`, or README files.

| Key | Value |
| --- | --- |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_SECRET_KEY` | `<generate securely in Render>` (use Render's **Generate** value button; 50+ random characters) |
| `DJANGO_ALLOWED_HOSTS` | `auren.onrender.com` (use your actual service's `.onrender.com` hostname if different) |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://auren.onrender.com` (must match `https://` + your service hostname) |
| `DJANGO_BEHIND_HTTPS_PROXY` | `true` |
| `DATABASE_URL` | `<Render PostgreSQL internal connection string>` (or link the database to the service so Render injects it) |
| `BOT_TOKEN` | `<existing Telegram bot token, entered privately>` |
| `ADMIN_CHAT_ID` | `<administrator chat ID>` |
| `GEMINI_API_KEY` | `<Gemini key, entered privately>` |
| `GEMINI_MODEL` | `<configured model>` (Gemini model name, e.g. the model you configured locally) |
| `AUREN_SITE_URL` | `https://auren.onrender.com` |

Important `DATABASE_URL` notes:
- `DATABASE_URL` must be available **during the build** (so `python manage.py migrate` connects to PostgreSQL) **and at runtime**. Render exposes environment variables to both build and runtime steps; verify `DATABASE_URL` is defined on the web service itself (not only on the database).
- Optional database settings: `DATABASE_SSL_REQUIRE` defaults to `true` when `DJANGO_DEBUG=false` and produces `sslmode=require` (which Render Postgres supports on both internal and external URLs); only set `DATABASE_SSL_REQUIRE=false` for a non-TLS local database — leave it unset on Render. `DATABASE_CONN_MAX_AGE` defaults to `600` seconds and `DATABASE_CONNECT_TIMEOUT` defaults to `10` seconds.
- Fail-closed behavior: with `DJANGO_DEBUG=false`, the app **refuses to start** if `DJANGO_SECRET_KEY` is missing or if `DATABASE_URL` is missing — it never silently falls back to ephemeral SQLite in production. (An explicitly supplied `sqlite:///...` `DATABASE_URL` is honored when you deliberately provide one.)

Other optional Render variables:
- `WEB_CONCURRENCY` (default `2` in the Start Command) — Gunicorn worker count.
- `DJANGO_LOG_LEVEL` (default `INFO`) — Python logging level.
- `DJANGO_MEDIA_ROOT` — only set when using a persistent disk (see Media section below).
- `WHITENOISE_MAX_AGE` — standard WhiteNoise cache max-age in seconds for non-fingerprinted static files (defaults to `60` in production).
- Do **not** set `DJANGO_SECURE_COOKIES=false`, `DJANGO_SECURE_SSL_REDIRECT=false` or `DJANGO_SECURE_HSTS_SECONDS=0` in production; when `DJANGO_DEBUG=false` they default to secure cookies, HTTPS redirect and 1-year HSTS (`includeSubDomains`, `preload`), and `DJANGO_BEHIND_HTTPS_PROXY=true` enables `SECURE_PROXY_SSL_HEADER` so `X-Forwarded-Proto: https` from Render's edge proxy is trusted and HTTPS redirects do not loop.

### 4. What `build.sh` does

`build.sh` uses `set -euo pipefail` (stops immediately on the first failing command) and runs:
1. Guard check: exits with code 1 immediately if `DATABASE_URL` is empty (never migrates ephemeral SQLite by accident).
2. `python -m pip install -r requirements.txt`
3. `python manage.py collectstatic --no-input` (collects static files into `staticfiles/` and pre-compresses `.gz` variants for WhiteNoise).
4. `python manage.py migrate --no-input` against `DATABASE_URL` (PostgreSQL on Render).
5. Idempotent demo seeders: `seed_showcase`, `seed_bella`, `seed_grand_palace`, `seed_luxora`.
   - Fresh Render PostgreSQL databases start empty, and Free web services have **no Shell access**, so the build seeds the showcase projects and demo catalogs automatically.
   - All four commands use `update_or_create` (keyed by slug/name/SKU/room number). They never delete orders, bookings, reservations or uploads, and they only attach committed demo image filenames when the field is empty and the image file exists under `MEDIA_ROOT`.
   - Because `migrate` runs during the build rather than a pre-deploy hook (Render pre-deploy commands are a paid-only feature), keep model changes backward-compatible across deploys.

### 5. Static files (WhiteNoise)

- `whitenoise.middleware.WhiteNoiseMiddleware` is registered **immediately after** `django.middleware.security.SecurityMiddleware`.
- `STATIC_URL = "/static/"`, `STATIC_ROOT = BASE_DIR / "staticfiles"` (gitignored build output).
- Uses Django 6.1's `STORAGES` dictionary (not removed legacy `STATICFILES_STORAGE`):
  - `STORAGES["staticfiles"]["BACKEND"] = "whitenoise.storage.CompressedStaticFilesStorage"`: pre-compresses compressible assets (`.gz`) during `collectstatic` and WhiteNoise serves them with `Content-Encoding: gzip`. Unlike manifest storage, it never raises a missing-manifest `ValueError` when `{% static %}` renders before `collectstatic` (for example during `python manage.py test` on a fresh checkout). Filenames are not content-hashed, so WhiteNoise sends `Cache-Control: max-age=60, public` (override with `WHITENOISE_MAX_AGE` if desired) rather than year-long immutable caching.
  - `STORAGES["default"]["BACKEND"] = "django.core.files.storage.FileSystemStorage"`: `ImageField.url` returns `/media/<name>` (never routed through WhiteNoise).
- All templates reference assets with `{% static %}` and no CSS file uses `url(...)` asset references. Fonts are loaded from Google Fonts via `<link>` tags in base templates, so external font loading requires internet access in the browser (not local font files in `static/`).

### 6. Media files — strategy and honest limitations

WhiteNoise serves `STATIC_ROOT` **only** and does **not** serve `MEDIA_URL`. This project never pretends WhiteNoise serves user uploads.

**How media is served with `DEBUG=False`:**
`config/urls.py` registers an explicit `/media/<path>` route (`serve_media`) that wraps `django.views.static.serve` with `show_indexes=False` and reads `settings.MEDIA_ROOT` per request (using `safe_join` to reject path traversal). Django's static-file `static()` helper is only used in development and is not relied on in production. `FileSystemStorage` remains the default storage, so `ImageField.url`, `cover_image.url` and template references work unchanged (`/media/...`).

| Media source | Works after deploy on Render Free? | Persists across restarts / redeploys? |
| --- | --- | --- |
| **Committed demo images** in Git (`media/` — project covers/screenshots, Bella menu photos, Grand Palace room photos, Luxora product photos; 48 files tracked in Git) | **Yes** — shipped in the Git checkout inside the container, served by `serve_media` at `/media/...` with `DEBUG=False`. Seeders attach their relative paths on a fresh database. | **Yes** — they are part of the Git repository on every deploy. |
| **New uploads via Django admin** on Render Free (default `MEDIA_ROOT`) | Temporarily, until the filesystem resets — `/media/...` URL works while the file is on the container's local disk. | **No.** Render's default filesystem is ephemeral. Uploaded files are lost on redeploy, restart, manual restart, or spin-down/wake cycle on Free services. Free services **cannot** attach persistent disks. |

Never treat local `MEDIA_ROOT` on a Free Render service as permanent storage for real business uploads.

**Option A — Persistent disk (paid web services only)**
- Requires upgrading the web service to a paid instance type, attaching a **Persistent Disk** (for example mounted at `/var/data/auren-media`) and setting:
  - `DJANGO_MEDIA_ROOT=/var/data/auren-media`
- `serve_media` checks the external `MEDIA_ROOT` first (new uploads) and automatically falls back to the committed repository `media/` folder when a file is not on the disk — so a brand-new, empty disk never breaks committed demo images.
- Important Render disk caveats (see [Render Persistent Disks docs](https://render.com/docs/disks)):
  - Disks are **not mounted during `build.sh`** (only mounted at runtime). That is why `serve_media` has a repository `media/` fallback instead of relying on copying files to the disk during build.
  - Attaching a disk **disables zero-downtime deploys** and **prevents horizontal scaling** (a disk can only attach to one instance).
  - A newly created disk starts empty: previously uploaded files that exist only in an old container filesystem or database rows referencing uploads not yet on the disk will need to be copied over (via Render Shell on a paid service). Also note the `seed_*` commands look for demo images inside `settings.MEDIA_ROOT` — on a brand-new empty database with a custom empty `DJANGO_MEDIA_ROOT`, run seeders before switching `DJANGO_MEDIA_ROOT` (or copy `media/*` into the disk directory via Shell) so demo image filenames get attached in the database.

**Option B — External object storage (recommended for production uploads / scaling)**
- For durable admin uploads, multiple instances, zero-downtime deploys and scaling, use an external object store (Amazon S3, Cloudflare R2, etc.).
- `django-storages` is **not currently installed** — it is intentionally not pretended or faked here. To enable it later:
  1. Add `django-storages` and your backend client (for example `boto3` for S3/R2) to `requirements.txt`.
  2. Change `STORAGES["default"]` in `config/settings.py` to the S3-compatible storage backend and configure its bucket/credentials/endpoint via environment variables (never hardcoded).
  3. Because every template uses `.url` / `ImageField.url` (and not hardcoded `/media/` strings), `ImageField.url` will automatically return object-storage/CDN URLs without changing model fields or templates. Committed demo images already in Postgres reference relative paths, which remote storage backends resolve via their own `.url()` once the files are uploaded/synced to the bucket.

### 7. Health checks and creating the first admin superuser

**Health check**
- Render's default TCP port checks work out of the box.
- Optionally set **Settings → Health Check Path** to `/robots.txt`. It is lightweight, returns `200` `text/plain`, needs no database query, and Render accepts `2xx`/`3xx` responses (Render sends `Host: <service>.onrender.com`, so keep that host in `DJANGO_ALLOWED_HOSTS`).

**Create an admin superuser (works even on Render Free, which has no Shell)**
`build.sh` already applied migrations to Render Postgres, so once the first deploy succeeds, run `createsuperuser` from your own computer using the database's **External Database URL** (TLS is required on Render Postgres):

- bash / macOS / Linux:
  ```bash
  DJANGO_DEBUG=false \
  DJANGO_SECRET_KEY="<any-temporary-random-local-string>" \
  DJANGO_ALLOWED_HOSTS="auren.onrender.com" \
  DATABASE_SSL_REQUIRE="true" \
  DATABASE_URL="<Render PostgreSQL External Database URL>" \
  python manage.py createsuperuser
  ```
- PowerShell (Windows): set the same variables with `$env:VAR = "..."` before running `python manage.py createsuperuser`, then remove them afterwards (`Remove-Item Env:DATABASE_URL`, etc.).
- Use the **External** URL (the Internal URL only resolves inside Render's private network), never commit the URL, and clear it from your terminal session/history afterwards. Then sign in at `https://auren.onrender.com/admin/`.

### 8. Behavior of existing features in production

- **Main site, admin, order submission, models, migrations, URLs, static assets, demos:** unchanged and verified with `DEBUG=False`. Legacy `/shop/` still redirects (`301`) to `/demos/luxora/`.
- **Telegram order notifications + retry:** web requests trigger `deliver_order_notification` via `transaction.on_commit` inside Gunicorn web workers using `BOT_TOKEN` and `ADMIN_CHAT_ID` from environment variables. Delivery state (`sent`/`failed`/`pending`), `attempt_count` and `last_error_code` are stored in PostgreSQL; failed notifications remain retryable (admin retry action and service helpers unchanged). Without valid credentials the order is still saved and its notification is marked `failed` with `credentials_missing` (never crashes checkout).
  - Note on `.env`: `config/telegram_bot/config.py` loads `config/telegram_bot/.env` (gitignored) **without overriding** existing environment variables. On Render that file does not exist, so Render's environment variables are used directly. Locally, exporting empty `BOT_TOKEN=""` / `ADMIN_CHAT_ID=""` prevents `.env` fallback if you want to test `credentials_missing` behavior without sending real Telegram messages.
  - Standalone polling bots (`config/telegram_bot/bot.py` and `telegram_bot/bot.py`) are separate scripts and are **not** started by Gunicorn. Only web-triggered Telegram notifications run inside the web service (a standalone polling bot would need its own Background Worker service if you ever wanted it hosted).
- **Gemini AI assistant:** real backend in `orders/gemini_provider.py` using `GEMINI_API_KEY` and `GEMINI_MODEL`. With `GEMINI_API_KEY` set, `/api/assistant/` calls Gemini over HTTPS (20s timeout). Without a key it returns an explicit `503 {"success": false, "error_code": "provider_not_configured"}` — never a fake reply. The endpoint's per-IP rate limit uses Django's default `LocMemCache`, which is **per-process**: with multiple Gunicorn workers (`WEB_CONCURRENCY=2`) each worker keeps its own counter, so configure a shared cache (e.g. Redis) if strict cross-worker rate limiting is required.
- **Logs and caching:** `LOGGING` writes to console so warnings/errors appear in Render logs. No shared cache server is required by default.
