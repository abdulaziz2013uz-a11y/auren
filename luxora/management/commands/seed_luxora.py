"""Seed LUXORA with a professional demonstration catalogue.

Idempotent: running it again updates copy/prices instead of duplicating rows.
No customer accounts, reviews or sales figures are invented.
"""

from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from luxora.models import Category, Product

CATEGORIES = [
    ("Ready-to-wear", "Tailoring, shirting and dresses cut in small runs."),
    ("Leather goods", "Full-grain leather, made by two family ateliers."),
    ("Knitwear", "Merino and cashmere, knitted in northern Italy."),
    ("Jewellery", "Hand-finished gold vermeil and freshwater pearls."),
]

PRODUCTS = [
    {
        "category": "Ready-to-wear",
        "name": "Aurelia Silk Shirt",
        "sku": "LX-RTW-001",
        "price": "245.00",
        "stock": 14,
        "sizes": "XS, S, M, L, XL",
        "colors": "Ivory, Black, Sand",
        "featured": True,
        "short": "Bias-cut silk shirt with a soft collar and French seams.",
        "description": "Cut on the bias so it moves with the body, the Aurelia is made from 22-momme mulberry silk in a family mill outside Como.\n\nMother-of-pearl buttons, French seams throughout and a curved hem that sits well untucked. Dry clean or hand wash cold.",
    },
    {
        "category": "Ready-to-wear",
        "name": "Marlowe Wool Blazer",
        "sku": "LX-RTW-002",
        "price": "420.00",
        "stock": 9,
        "sizes": "S, M, L, XL",
        "colors": "Charcoal, Camel",
        "featured": True,
        "short": "Single-breasted blazer in Italian virgin wool.",
        "description": "A softly structured shoulder, half-canvassed construction and a lining in cupro. Cut from 280gsm virgin wool woven in Biella.\n\nTwo flap pockets, a welt breast pocket and working cuffs. Made in a small workshop in Tashkent.",
    },
    {
        "category": "Ready-to-wear",
        "name": "Isolde Column Dress",
        "sku": "LX-RTW-003",
        "price": "365.00",
        "discount": "292.00",
        "stock": 6,
        "sizes": "XS, S, M, L",
        "colors": "Ink, Oyster",
        "featured": False,
        "short": "Floor-length column dress in fluid crepe.",
        "description": "A clean column in heavy crepe with a concealed side zip and a deep back vent. Fully lined in silk habotai.\n\nSits at the natural waist without clinging. Hand wash cold, dry flat.",
    },
    {
        "category": "Ready-to-wear",
        "name": "Perrin Linen Trouser",
        "sku": "LX-RTW-004",
        "price": "190.00",
        "stock": 18,
        "sizes": "XS, S, M, L, XL",
        "colors": "Oat, Olive, Black",
        "featured": False,
        "short": "Wide-leg trouser in washed European linen.",
        "description": "High-rise, wide-leg and pressed with a single front pleat. Cut from 240gsm washed linen that softens with wear.\n\nSide pockets, belt loops and a hook-and-bar closure.",
    },
    {
        "category": "Leather goods",
        "name": "Valletta Leather Tote",
        "sku": "LX-LTH-001",
        "price": "480.00",
        "stock": 7,
        "colors": "Cognac, Black, Ivory",
        "featured": True,
        "short": "Structured tote in vegetable-tanned full-grain leather.",
        "description": "One piece of vegetable-tanned leather, folded rather than seamed, with hand-painted edges and solid brass hardware.\n\nFits a 14-inch laptop. Unlined so it patinas honestly. Made in a two-person workshop in Florence.",
    },
    {
        "category": "Leather goods",
        "name": "Corso Card Holder",
        "sku": "LX-LTH-002",
        "price": "95.00",
        "stock": 32,
        "colors": "Cognac, Black, Ink",
        "featured": False,
        "short": "Four-pocket card holder, saddle-stitched by hand.",
        "description": "Cut from the same hides as the Valletta tote and saddle-stitched with waxed linen thread.\n\nFour card pockets and a central note sleeve. Comes in a cotton dust bag.",
    },
    {
        "category": "Leather goods",
        "name": "Rialto Shoulder Bag",
        "sku": "LX-LTH-003",
        "price": "390.00",
        "discount": "312.00",
        "stock": 4,
        "colors": "Black, Chocolate",
        "featured": False,
        "short": "Compact shoulder bag with an adjustable strap.",
        "description": "A soft, slouchy shape in glove-soft calf leather with a magnetic closure and an interior zip pocket.\n\nAdjustable strap from shoulder to crossbody. Brushed brass fittings.",
    },
    {
        "category": "Knitwear",
        "name": "Aster Cashmere Crew",
        "sku": "LX-KNT-001",
        "price": "310.00",
        "stock": 11,
        "sizes": "XS, S, M, L, XL",
        "colors": "Oatmeal, Ink, Moss",
        "featured": True,
        "short": "Two-ply cashmere crew neck, fully fashioned.",
        "description": "Knitted from grade-A Inner Mongolian cashmere, two-ply and fully fashioned so there is no waste at the seams.\n\nRibbed collar, cuffs and hem. Hand wash cold and dry flat.",
    },
    {
        "category": "Knitwear",
        "name": "Nocturne Merino Turtleneck",
        "sku": "LX-KNT-002",
        "price": "225.00",
        "stock": 15,
        "sizes": "S, M, L, XL",
        "colors": "Black, Charcoal, Cream",
        "featured": False,
        "short": "Fine-gauge merino turtleneck with a relaxed neck.",
        "description": "Extra-fine 19.5-micron merino that sits close without itching. A folded neck that stays put and a slightly longer body.\n\nMachine washable on wool cycle.",
    },
    {
        "category": "Jewellery",
        "name": "Lune Pearl Drop Earrings",
        "sku": "LX-JWL-001",
        "price": "160.00",
        "stock": 20,
        "colors": "Gold vermeil",
        "featured": True,
        "short": "Freshwater pearl drops on 18k gold vermeil.",
        "description": "Baroque freshwater pearls, each one different, suspended from hand-shaped vermeil hooks.\n\nApproximately 3cm drop. Nickel-free and presented in a linen pouch.",
    },
    {
        "category": "Jewellery",
        "name": "Solene Signet Ring",
        "sku": "LX-JWL-002",
        "price": "210.00",
        "stock": 12,
        "sizes": "48, 50, 52, 54, 56",
        "colors": "Gold vermeil, Silver",
        "featured": False,
        "short": "Oval signet with a brushed, unengraved face.",
        "description": "A solid signet in recycled sterling silver, heavy-plated in 18k gold. The face is left blank for engraving at any good jeweller.\n\nMade in a small studio in Lisbon.",
    },
]


class Command(BaseCommand):
    help = "Create or update the LUXORA demonstration catalogue."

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

        for index, data in enumerate(PRODUCTS):
            Product.objects.update_or_create(
                sku=data["sku"],
                defaults={
                    "category": categories[data["category"]],
                    "name": data["name"],
                    "brand": "LUXORA Atelier",
                    "short_description": data["short"],
                    "description": data["description"],
                    "price": Decimal(data["price"]),
                    "discount_price": Decimal(data["discount"])
                    if data.get("discount")
                    else None,
                    "stock": data["stock"],
                    "sizes": data.get("sizes", ""),
                    "colors": data.get("colors", ""),
                    "is_featured": data["featured"],
                    "is_active": True,
                },
            )

        self._attach_images()
        self.stdout.write(
            self.style.SUCCESS(
                f"LUXORA ready: {Category.objects.count()} collections, "
                f"{Product.objects.count()} products."
            )
        )

    def _attach_images(self):
        """Attach generated demo photos when they exist on disk."""
        product_dir = Path(settings.MEDIA_ROOT) / "luxora" / "products"
        if not product_dir.exists():
            return
        images = sorted(product_dir.glob("*.jpg"))
        if not images:
            return
        for index, product in enumerate(Product.objects.order_by("pk")):
            if product.cover_image:
                continue
            product.cover_image.name = f"luxora/products/{images[index % len(images)].name}"
            product.save(update_fields=["cover_image"])
