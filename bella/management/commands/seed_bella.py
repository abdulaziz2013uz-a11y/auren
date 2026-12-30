"""Seed BELLA's demonstration menu. Idempotent; no fake reviews or sales."""

from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from bella.models import Category, MenuItem

CATEGORIES = [
    ("Antipasti", "Small plates to begin, meant for the middle of the table."),
    ("Pasta fresca", "Rolled and cut by hand every morning."),
    ("Secondi", "Wood-fired and slow-roasted main courses."),
    ("Dolci", "Desserts made in the pastry kitchen."),
]

ITEMS = [
    ("Antipasti", "Burrata e Pomodoro", "Creamy burrata, heirloom tomatoes, basil oil", "18.00", True, False, "dairy",
     "Burrata from a small dairy, served with tomatoes from the Sunday market, Sicilian olive oil and torn basil. Sea salt, cracked pepper, warm focaccia."),
    ("Antipasti", "Carciofi Fritti", "Crisp fried artichokes, lemon, sea salt", "14.00", True, False, "gluten",
     "Artichoke hearts in a light batter, fried to order and finished with lemon and flaked salt. Best eaten with your hands."),
    ("Antipasti", "Tagliere Bella", "Cured meats, pecorino, honey, focaccia", "24.00", False, False, "gluten, dairy",
     "A board for two: finocchiona, prosciutto di Parma aged 18 months, pecorino sardo, chestnut honey and our wood-oven focaccia."),
    ("Pasta fresca", "Tagliatelle al Ragù", "Eight-hour beef and pork ragù, parmigiano", "26.00", False, False, "gluten, dairy, egg",
     "Our signature. Egg tagliatelle with a ragù cooked slowly for eight hours, finished with parmigiano reggiano aged 24 months. On the menu since we opened."),
    ("Pasta fresca", "Cacio e Pepe", "Tonnarelli, pecorino romano, black pepper", "22.00", True, False, "gluten, dairy",
     "Three ingredients, no shortcuts. Tonnarelli tossed with pecorino romano and toasted black pepper, using pasta water to build the sauce."),
    ("Pasta fresca", "Ravioli di Zucca", "Pumpkin ravioli, sage brown butter, amaretti", "24.00", True, False, "gluten, dairy, egg, nuts",
     "Roasted pumpkin and ricotta in thin pasta, with sage butter and a scattering of crushed amaretti. A northern Italian autumn classic."),
    ("Pasta fresca", "Linguine alle Vongole", "Clams, white wine, garlic, chilli, parsley", "28.00", False, True, "gluten, shellfish",
     "Fresh clams opened in white wine with garlic, a little chilli and flat parsley. No cream, ever."),
    ("Secondi", "Branzino al Forno", "Whole sea bass, fennel, lemon, salsa verde", "34.00", False, False, "fish",
     "Whole sea bass baked in the wood oven over fennel and lemon, served with a bright salsa verde and roasted potatoes."),
    ("Secondi", "Pollo alla Milanese", "Breaded chicken breast, rocket, lemon", "29.00", False, False, "gluten, egg, dairy",
     "A generous chicken breast, breaded and pan-fried in clarified butter, topped with rocket and lemon. Simple and properly done."),
    ("Secondi", "Melanzane alla Parmigiana", "Layered aubergine, tomato, mozzarella", "23.00", True, False, "dairy",
     "Aubergine sliced thin, fried lightly, layered with slow tomato sauce and mozzarella, then baked to order. Our most-ordered vegetarian dish."),
    ("Dolci", "Tiramisù della Casa", "Mascarpone, espresso, savoiardi, cocoa", "12.00", True, False, "dairy, egg, gluten",
     "Made each morning in a single tray. Espresso from our bar, mascarpone, savoiardi and bitter cocoa. Nothing else."),
    ("Dolci", "Panna Cotta ai Frutti Rossi", "Vanilla panna cotta, red berry compote", "11.00", True, False, "dairy",
     "Set cream with a Madagascar vanilla bean, served with berries macerated in a little sugar and lemon."),
    ("Dolci", "Cannoli Siciliani", "Two cannoli, ricotta, pistachio, candied orange", "10.00", False, False, "gluten, dairy, nuts",
     "Shells fried to order and filled with sheep's ricotta, pistachio from Bronte and candied orange."),
]


class Command(BaseCommand):
    help = "Create or update BELLA's demonstration menu."

    def handle(self, *args, **options):
        categories = {}
        for index, (name, description) in enumerate(CATEGORIES):
            category, _ = Category.objects.update_or_create(
                name=name,
                defaults={
                    "description": description,
                    "display_order": index,
                    "is_active": True,
                },
            )
            categories[name] = category

        for index, row in enumerate(ITEMS):
            (
                category_name,
                name,
                short,
                price,
                vegetarian,
                spicy,
                allergens,
                description,
            ) = row
            MenuItem.objects.update_or_create(
                name=name,
                defaults={
                    "category": categories[category_name],
                    "short_description": short,
                    "description": description,
                    "price": Decimal(price),
                    "allergens": allergens,
                    "is_vegetarian": vegetarian,
                    "is_spicy": spicy,
                    "is_featured": index in {0, 3, 4, 10},
                    "is_available": True,
                },
            )

        self._attach_images()
        self.stdout.write(
            self.style.SUCCESS(
                f"BELLA ready: {Category.objects.count()} sections, "
                f"{MenuItem.objects.count()} dishes."
            )
        )

    def _attach_images(self):
        menu_dir = Path(settings.MEDIA_ROOT) / "bella" / "menu"
        if not menu_dir.exists():
            return
        images = sorted(menu_dir.glob("*.jpg"))
        if not images:
            return
        for index, item in enumerate(MenuItem.objects.order_by("pk")):
            if item.image:
                continue
            item.image.name = f"bella/menu/{images[index % len(images)].name}"
            item.save(update_fields=["image"])
