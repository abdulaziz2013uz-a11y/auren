"""Deployment configuration tests (Render, PostgreSQL, WhiteNoise, media, security)."""

import tempfile
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.test import TestCase, override_settings

from config.settings import _database_config


class DatabaseConfigTests(TestCase):
    def test_local_dev_defaults_to_existing_sqlite_file(self):
        cfg = _database_config(debug=True, environ={})["default"]
        self.assertEqual(cfg["ENGINE"], "django.db.backends.sqlite3")
        self.assertEqual(Path(cfg["NAME"]), settings.BASE_DIR / "db.sqlite3")

    def test_production_without_database_url_refuses_sqlite(self):
        with self.assertRaises(ImproperlyConfigured):
            _database_config(debug=False, environ={})

    def test_postgres_database_url_is_used_instead_of_sqlite_in_production(self):
        url = (
            "postgresql://dummyuser:dummy%40pass@dpg-dummy-a:5432/aurendb"
        )
        cfg = _database_config(
            debug=False,
            environ={"DATABASE_URL": url},
        )["default"]
        self.assertEqual(cfg["ENGINE"], "django.db.backends.postgresql")
        self.assertNotEqual(cfg["ENGINE"], "django.db.backends.sqlite3")
        self.assertEqual(cfg["NAME"], "aurendb")
        self.assertEqual(cfg["USER"], "dummyuser")
        self.assertEqual(cfg["PASSWORD"], "dummy@pass")
        self.assertEqual(cfg["HOST"], "dpg-dummy-a")
        self.assertEqual(str(cfg["PORT"]), "5432")
        self.assertEqual(cfg["CONN_MAX_AGE"], 600)
        self.assertTrue(cfg["CONN_HEALTH_CHECKS"])
        self.assertEqual(cfg["OPTIONS"]["sslmode"], "require")
        self.assertEqual(cfg["OPTIONS"]["connect_timeout"], 10)

    def test_postgres_url_overrides_sqlite_even_with_debug_enabled(self):
        cfg = _database_config(
            debug=True,
            environ={"DATABASE_URL": "postgres://u:p@localhost:5432/db"},
        )["default"]
        self.assertEqual(cfg["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(cfg["HOST"], "localhost")

    def test_database_ssl_require_can_be_disabled_explicitly(self):
        cfg = _database_config(
            debug=False,
            environ={
                "DATABASE_URL": "postgresql://u:p@internal-host:5432/db",
                "DATABASE_SSL_REQUIRE": "false",
            },
        )["default"]
        self.assertNotIn("sslmode", cfg.get("OPTIONS", {}))

    def test_database_ssl_require_blank_value_keeps_secure_prod_default(self):
        cfg = _database_config(
            debug=False,
            environ={
                "DATABASE_URL": "postgresql://u:p@internal-host:5432/db",
                "DATABASE_SSL_REQUIRE": "   ",
            },
        )["default"]
        self.assertEqual(cfg["OPTIONS"]["sslmode"], "require")

    def test_sqlite_database_url_is_honored_when_explicitly_supplied(self):
        cfg = _database_config(
            debug=True,
            environ={"DATABASE_URL": "sqlite:///C:/tmp/explicit.sqlite3"},
        )["default"]
        self.assertEqual(cfg["ENGINE"], "django.db.backends.sqlite3")
        self.assertIn("explicit.sqlite3", str(cfg["NAME"]))


class ProductionSettingsAndMediaTests(TestCase):
    def test_whitenoise_middleware_immediately_after_security_middleware(self):
        self.assertEqual(
            settings.MIDDLEWARE[0],
            "django.middleware.security.SecurityMiddleware",
        )
        self.assertEqual(
            settings.MIDDLEWARE[1],
            "whitenoise.middleware.WhiteNoiseMiddleware",
        )

    def test_storages_use_django_61_dict_and_whitenoise_compressed_storage(self):
        self.assertEqual(settings.STATIC_URL, "/static/")
        self.assertTrue(settings.STATIC_ROOT)
        self.assertEqual(
            settings.STORAGES["staticfiles"]["BACKEND"],
            "whitenoise.storage.CompressedStaticFilesStorage",
        )
        self.assertEqual(
            settings.STORAGES["default"]["BACKEND"],
            "django.core.files.storage.FileSystemStorage",
        )
        self.assertEqual(settings.MEDIA_URL, "/media/")

    @override_settings(DEBUG=False)
    def test_production_urls_resolve_media_files_from_media_root(self):
        with tempfile.TemporaryDirectory() as media_dir:
            image_rel = "projects/covers/sample.jpg"
            image_path = Path(media_dir) / image_rel
            image_path.parent.mkdir(parents=True)
            payload = b"\xff\xd8\xff\xe0fake-jpeg-payload"
            image_path.write_bytes(payload)

            with self.settings(MEDIA_ROOT=media_dir):
                response = self.client.get(f"/media/{image_rel}", secure=True)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(b"".join(response.streaming_content), payload)
                response.close()

            # Missing files and traversal attempts must never leak files.
            missing = self.client.get(
                "/media/projects/covers/missing.jpg", secure=True
            )
            self.assertEqual(missing.status_code, 404)
            traversal = self.client.get(
                "/media/%2e%2e/config/settings.py", secure=True
            )
            self.assertIn(traversal.status_code, {400, 403, 404})

    @override_settings(DEBUG=False)
    def test_external_media_root_serves_uploads_and_falls_back_to_committed_demo_media(self):
        # Committed file that really exists in the repository's media/ folder.
        repo_rel = "projects/covers/luxora.jpg"
        repo_file = Path(settings.BASE_DIR) / "media" / repo_rel
        self.assertTrue(repo_file.exists(), "committed demo cover must be in repo")

        with tempfile.TemporaryDirectory() as external_root:
            upload_rel = "uploads/admin-cover.jpg"
            upload_path = Path(external_root) / upload_rel
            upload_path.parent.mkdir(parents=True)
            upload_bytes = b"\xff\xd8\xff\xe0uploaded-on-disk-bytes"
            upload_path.write_bytes(upload_bytes)

            with self.settings(MEDIA_ROOT=external_root):
                # New uploads on the external directory are served first.
                up = self.client.get(f"/media/{upload_rel}", secure=True)
                self.assertEqual(up.status_code, 200)
                self.assertEqual(b"".join(up.streaming_content), upload_bytes)
                up.close()

                # Committed demo asset missing from external disk falls back to repo.
                demo = self.client.get(f"/media/{repo_rel}", secure=True)
                self.assertEqual(demo.status_code, 200)
                self.assertEqual(
                    b"".join(demo.streaming_content), repo_file.read_bytes()
                )
                demo.close()

                # Traversal must never fall back or leak project source files.
                bad = self.client.get(
                    "/media/%2e%2e/config/settings.py", secure=True
                )
                self.assertIn(bad.status_code, {400, 403, 404})
                self.assertNotIn(b"DJANGO_SECRET_KEY", bad.content)

    def test_secret_key_required_when_debug_false_via_subprocess(self):
        import os
        import subprocess
        import sys

        env = dict(os.environ)
        env.pop("DJANGO_SECRET_KEY", None)
        env.pop("SECRET_KEY", None)
        env["DJANGO_DEBUG"] = "false"
        env["DATABASE_URL"] = "postgresql://u:p@localhost:5432/db"
        result = subprocess.run(
            [sys.executable, "manage.py", "check"],
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY", result.stderr + result.stdout)
