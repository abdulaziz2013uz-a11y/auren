"""Seed GRAND PALACE with room types, facilities and physical rooms."""

from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from grandpalace.models import Facility, Room, RoomType

HOTEL_FACILITIES = [
    ("Rooftop pool", "Heated, open from 06:00 to 22:00 with a bar in season."),
    ("Hammam & spa", "Traditional hammam, two treatment rooms and a steam suite."),
    ("Fitness studio", "Technogym equipment, open 24 hours for guests."),
    ("Concierge", "Tours, drivers and restaurant bookings, around the clock."),
    ("Business lounge", "Two meeting rooms and a quiet library on the mezzanine."),
    ("Airport transfer", "Complimentary for suites; arranged for all other rooms."),
]

ROOM_FACILITIES = [
    ("King bed", "In the room"),
    ("Rain shower", "In the room"),
    ("Nespresso machine", "In the room"),
    ("Minibar", "In the room"),
    ("Smart TV", "In the room"),
    ("Private terrace", "In the room"),
    ("Butler service", "In the room"),
    ("Bathtub", "In the room"),
]

ROOM_TYPES = [
    {
        "name": "Courtyard Room",
        "tagline": "A quiet room facing the inner garden",
        "price": "180.00",
        "size": 32,
        "guests": 2,
        "bed": "Queen bed",
        "view": "Courtyard",
        "order": 1,
        "rooms": ["101", "102", "103", "104"],
        "facilities": ["King bed", "Rain shower", "Nespresso machine", "Smart TV"],
        "description": "Our entry category, and the quietest rooms in the house. A queen bed, a marble bathroom with a rain shower and windows onto the courtyard garden.\n\nBreakfast, spa access and airport transfer are included. Rooms sit on floors one and two and are reachable by lift.",
    },
    {
        "name": "Palace Deluxe",
        "tagline": "More space, and a view over Palace Square",
        "price": "260.00",
        "size": 44,
        "guests": 3,
        "bed": "King bed",
        "view": "City",
        "order": 2,
        "rooms": ["201", "202", "203", "204", "205"],
        "facilities": ["King bed", "Bathtub", "Rain shower", "Nespresso machine", "Minibar", "Smart TV"],
        "description": "A generous king room with a seating corner, a writing desk and windows over Palace Square. The bathroom has both a deep tub and a rain shower.\n\nAn extra bed can be added for a third guest. Interconnecting pairs are available on request.",
    },
    {
        "name": "Silk Suite",
        "tagline": "A separate living room and Margilan silk",
        "price": "390.00",
        "size": 68,
        "guests": 4,
        "bed": "King bed + sofa bed",
        "view": "Courtyard",
        "order": 3,
        "rooms": ["301", "302", "303"],
        "facilities": ["King bed", "Bathtub", "Rain shower", "Nespresso machine", "Minibar", "Smart TV", "Butler service"],
        "description": "A one-bedroom suite with a separate living room, dining table for four and textiles woven in Margilan. Bedroom and living room both open onto a shared terrace.\n\nButler service, daily pressing and a stocked minibar are included. Sleeps four with the sofa bed.",
    },
    {
        "name": "Palace Suite",
        "tagline": "The top floor, with a private terrace",
        "price": "640.00",
        "size": 110,
        "guests": 4,
        "bed": "Super king bed",
        "view": "Panoramic",
        "order": 4,
        "rooms": ["401", "402"],
        "facilities": ["King bed", "Private terrace", "Bathtub", "Rain shower", "Nespresso machine", "Minibar", "Smart TV", "Butler service"],
        "description": "The largest rooms in the hotel: a super king bedroom, a study, a dining room for six and a private terrace with a plunge pool.\n\nIncludes butler service, private airport transfer, daily breakfast in the suite and a hammam ritual for two.",
    },
]


class Command(BaseCommand):
    help = "Create or update GRAND PALACE demonstration inventory."

    def handle(self, *args, **options):
        facilities = {}
        for index, (name, description) in enumerate(ROOM_FACILITIES):
            facility, _ = Facility.objects.update_or_create(
                name=name,
                defaults={
                    "description": description,
                    "group": Facility.Group.ROOM,
                    "display_order": index,
                },
            )
            facilities[name] = facility

        for index, (name, description) in enumerate(HOTEL_FACILITIES):
            Facility.objects.update_or_create(
                name=name,
                defaults={
                    "description": description,
                    "group": Facility.Group.HOTEL,
                    "display_order": index,
                },
            )

        for data in ROOM_TYPES:
            room_type, _ = RoomType.objects.update_or_create(
                name=data["name"],
                defaults={
                    "tagline": data["tagline"],
                    "description": data["description"],
                    "price_per_night": Decimal(data["price"]),
                    "size_sqm": data["size"],
                    "max_guests": data["guests"],
                    "bed_type": data["bed"],
                    "view": data["view"],
                    "is_active": True,
                    "display_order": data["order"],
                },
            )
            room_type.facilities.set(
                [facilities[name] for name in data["facilities"] if name in facilities]
            )
            for number in data["rooms"]:
                Room.objects.update_or_create(
                    number=number,
                    defaults={
                        "room_type": room_type,
                        "floor": int(number[0]),
                        "is_active": True,
                    },
                )

        self._attach_images()
        self.stdout.write(
            self.style.SUCCESS(
                f"GRAND PALACE ready: {RoomType.objects.count()} room types, "
                f"{Room.objects.count()} rooms, {Facility.objects.count()} facilities."
            )
        )

    def _attach_images(self):
        from grandpalace.models import RoomImage

        image_dir = Path(settings.MEDIA_ROOT) / "grandpalace" / "rooms"
        if not image_dir.exists():
            return
        images = sorted(image_dir.glob("*.jpg"))
        if not images:
            return
        for index, room_type in enumerate(RoomType.objects.order_by("display_order")):
            if room_type.images.exists():
                continue
            for offset in range(2):
                image = images[(index * 2 + offset) % len(images)]
                RoomImage.objects.create(
                    room_type=room_type,
                    image=f"grandpalace/rooms/{image.name}",
                    alt_text=f"{room_type.name} at GRAND PALACE",
                    display_order=offset,
                )
