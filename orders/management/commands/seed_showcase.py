"""Publish the three working AUREN demo sites in the OUR WORK showcase.

Idempotent and additive: existing projects are updated by slug, never deleted.
No fake client names, reviews or performance claims are created.
"""

from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from orders.models import Project

PROJECTS = [
    {
        "slug": "luxora-premium-ecommerce",
        "title": "LUXORA — Premium E-Commerce",
        "category": Project.Category.ECOMMERCE,
        "demo_url": "/demos/luxora/",
        "technologies": "Django, Python, SQLite, HTML5, CSS3, JavaScript",
        "completed_at": date(2026, 11, 1),
        "featured": True,
        "cover": "luxora.jpg",
        "short": "A luxury fashion storefront with a live catalogue, session cart, cash-on-delivery checkout, customer accounts and a staff dashboard.",
        "overview": "LUXORA is a complete fashion e-commerce platform built as a working demonstration for AUREN CREATIVE TECHNOLOGIES. Every part of the customer journey is functional: browsing and filtering the collection, adding pieces to a bag, registering, checking out with cash on delivery, and tracking the order afterwards. Staff manage products, inventory and order status from a dedicated dashboard.",
        "requirements": "The brief for AUREN asked for a storefront that feels like a fashion house rather than a template: quiet editorial design, a real product catalogue with sizes and colours, server-side stock checks, customer accounts with order history, and an admin area that does not require the Django admin.",
        "solution": "Django models for collections, products, gallery images, customer profiles and orders, with prices and totals recalculated on the server at every step. The cart lives in the session and is validated against live stock inside a database transaction at checkout. Order numbers use an LX- prefix and demo data is stored in its own tables, so nothing mixes with AUREN agency enquiries.",
    },
    {
        "slug": "bella-ristorante",
        "title": "BELLA — Restaurant & Reservations",
        "category": Project.Category.RESTAURANT,
        "demo_url": "/demos/bella/",
        "technologies": "Django, Python, SQLite, HTML5, CSS3, JavaScript",
        "completed_at": date(2026, 11, 15),
        "featured": True,
        "cover": "bella.jpg",
        "short": "An Italian restaurant site with a full menu, online ordering, delivery or collection, and a validated table reservation system.",
        "overview": "BELLA is a working restaurant website: a browsable menu with sections and dietary filters, an ordering flow for delivery or collection, and a reservation request system that validates dates, opening hours, party size and duplicate slots before anything is saved. The dining room reviews and confirms every order and reservation from its own dashboard.",
        "requirements": "The restaurant needed a menu that is easy to update, online ordering without a third-party commission, and a reservation form that refuses impossible bookings rather than accepting them and apologising later.",
        "solution": "Menu sections, dishes, orders and reservations are separate Django models. Reservation validation runs on the server for past dates, the 120-day booking window, service hours and duplicate requests, and the form is protected by CSRF. Orders store a price snapshot per line so historic receipts never change when the menu is repriced.",
    },
    {
        "slug": "grand-palace-hotel",
        "title": "GRAND PALACE — Hotel Booking",
        "category": Project.Category.BUSINESS,
        "demo_url": "/demos/grand-palace/",
        "technologies": "Django, Python, SQLite, HTML5, CSS3, JavaScript",
        "completed_at": date(2026, 12, 1),
        "featured": True,
        "cover": "grand-palace.jpg",
        "short": "A five-star hotel site with live date availability, room galleries, a validated booking engine and a front-desk dashboard.",
        "overview": "GRAND PALACE demonstrates a hotel booking engine that actually checks availability. Guests search dates, see which room types are free, book with their details and receive a reference they can look up later. The front desk manages bookings, room status and rates, and the system refuses overlapping stays for the same physical room.",
        "requirements": "The brief was explicit: no double bookings. Availability had to be decided on the server against real room inventory, with sensible limits on date ranges, guest counts and stay length, and a confirmation page guests can return to.",
        "solution": "Room types, physical rooms, facilities, images and bookings are modelled separately. Booking creation runs inside a transaction that locks room rows, then allocates the first room with no overlapping active booking. A second overlap check guards staff status changes, and the public lookup requires both the reference and the booking email.",
    },
]


class Command(BaseCommand):
    help = "Publish the LUXORA, BELLA and GRAND PALACE demos in OUR WORK."

    def handle(self, *args, **options):
        covers = Path(settings.MEDIA_ROOT) / "projects" / "covers"
        for data in PROJECTS:
            project, created = Project.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "category": data["category"],
                    "short_description": data["short"],
                    "overview": data["overview"],
                    "client_requirements": data["requirements"],
                    "solution": data["solution"],
                    "technologies": data["technologies"],
                    "completed_at": data["completed_at"],
                    "demo_url": data["demo_url"],
                    "is_featured": data["featured"],
                    "is_published": True,
                },
            )
            cover = covers / data["cover"]
            if cover.exists() and not project.cover_image:
                project.cover_image.name = f"projects/covers/{cover.name}"
                project.save(update_fields=["cover_image"])
            self.stdout.write(
                f"{'Created' if created else 'Updated'} {project.title} -> "
                f"{project.demo_href}"
            )
        self.stdout.write(self.style.SUCCESS("Showcase seeded."))
