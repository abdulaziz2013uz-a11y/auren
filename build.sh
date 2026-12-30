#!/usr/bin/env bash
# Render build script (Linux build environment).
# Runs in order and exits immediately if any essential step fails.
set -euo pipefail

cd "$(dirname "$0")"

# Refuse to build without DATABASE_URL so `migrate` can never run against
# ephemeral SQLite during the build and leave Render PostgreSQL unmigrated.
if [ -z "${DATABASE_URL:-}" ]; then
  echo "ERROR: DATABASE_URL is not set. Link your Render PostgreSQL database and expose DATABASE_URL to the web service (build and runtime) before deploying." >&2
  exit 1
fi

echo "==> [1/4] Installing requirements"
python -m pip install -r requirements.txt

echo "==> [2/4] Collecting static files (WhiteNoise)"
python manage.py collectstatic --no-input

echo "==> [3/4] Applying database migrations via DATABASE_URL"
python manage.py migrate --no-input

echo "==> [4/4] Seeding demo showcase and demo catalogs (idempotent, non-destructive)"
# Fresh Render PostgreSQL instances start empty. These commands use
# update_or_create keyed by slug/name/SKU/number: they never delete orders,
# bookings, reservations, or uploaded files, and only attach a committed
# demo image when the model field is still empty and the file exists in
# MEDIA_ROOT (true for committed media/ files in the git checkout).
python manage.py seed_showcase
python manage.py seed_bella
python manage.py seed_grand_palace
python manage.py seed_luxora

echo "==> Build completed successfully."
