"""GRAND PALACE — hotel rooms, availability and bookings.

The booking layer is the important part: availability is decided by looking at
existing non-cancelled bookings for overlapping date ranges, never by trusting
anything submitted by the browser.
"""

import secrets
from datetime import timedelta
from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

MONEY = Decimal("0.01")


class Facility(models.Model):
    class Group(models.TextChoices):
        ROOM = "room", "In the room"
        HOTEL = "hotel", "Around the hotel"

    name = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=200, blank=True)
    group = models.CharField(max_length=10, choices=Group.choices, default=Group.HOTEL)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["group", "display_order", "name"]
        verbose_name_plural = "facilities"

    def __str__(self):
        return self.name


class RoomType(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    tagline = models.CharField(max_length=140, blank=True)
    description = models.TextField()
    price_per_night = models.DecimalField(
        max_digits=9,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("1.00"))],
    )
    size_sqm = models.PositiveSmallIntegerField(default=32)
    max_guests = models.PositiveSmallIntegerField(
        default=2, validators=[MinValueValidator(1), MaxValueValidator(8)]
    )
    bed_type = models.CharField(max_length=60, default="King bed")
    view = models.CharField(max_length=80, blank=True)
    facilities = models.ManyToManyField(Facility, blank=True, related_name="room_types")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "price_per_night"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:90] or "room"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("grandpalace:room_detail", args=[self.slug])

    @property
    def cover_image(self):
        first = self.images.first()
        return first.image if first else None

    @property
    def room_count(self):
        return self.rooms.filter(is_active=True).count()

    def available_rooms(self, check_in, check_out):
        """Rooms of this type with no overlapping booking."""
        overlapping = Booking.objects.filter(
            room__room_type=self,
            status__in=Booking.ACTIVE_STATUSES,
        ).filter(check_in__lt=check_out, check_out__gt=check_in)
        return self.rooms.filter(is_active=True).exclude(
            pk__in=overlapping.values("room_id")
        )

    def is_available(self, check_in, check_out):
        return self.available_rooms(check_in, check_out).exists()


class Room(models.Model):
    number = models.CharField(max_length=12, unique=True)
    room_type = models.ForeignKey(
        RoomType, on_delete=models.PROTECT, related_name="rooms"
    )
    floor = models.PositiveSmallIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["floor", "number"]

    def __str__(self):
        return f"Room {self.number} — {self.room_type.name}"


class RoomImage(models.Model):
    room_type = models.ForeignKey(
        RoomType, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="grandpalace/rooms/")
    alt_text = models.CharField(max_length=160, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.alt_text or f"Image for {self.room_type.name}"


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CHECKED_IN = "checked_in", "Checked in"
        CHECKED_OUT = "checked_out", "Checked out"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No show"

    ACTIVE_STATUSES = [
        Status.PENDING,
        Status.CONFIRMED,
        Status.CHECKED_IN,
    ]

    reference = models.CharField(max_length=18, unique=True, editable=False)
    room_type = models.ForeignKey(
        RoomType, on_delete=models.PROTECT, related_name="bookings"
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="bookings",
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    country = models.CharField(max_length=80, blank=True)
    check_in = models.DateField()
    check_out = models.DateField()
    adults = models.PositiveSmallIntegerField(default=1)
    children = models.PositiveSmallIntegerField(default=0)
    special_requests = models.TextField(blank=True)
    nightly_rate = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} — {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.reference:
            stamp = timezone.localdate().strftime("%y%m%d")
            while True:
                candidate = f"GP-{stamp}-{secrets.token_hex(2).upper()}"
                if not Booking.objects.filter(reference=candidate).exists():
                    self.reference = candidate
                    break
        super().save(*args, **kwargs)

    @property
    def nights(self):
        return max((self.check_out - self.check_in).days, 0)

    @property
    def guest_count(self):
        return self.adults + self.children

    @property
    def is_cancellable(self):
        return self.status in {self.Status.PENDING, self.Status.CONFIRMED} and (
            self.check_in >= timezone.localdate()
        )

    def get_absolute_url(self):
        return reverse("grandpalace:booking_detail", args=[self.reference])

    @classmethod
    def overlapping(cls, check_in, check_out, room=None, room_type=None):
        queryset = cls.objects.filter(
            status__in=cls.ACTIVE_STATUSES,
            check_in__lt=check_out,
            check_out__gt=check_in,
        )
        if room:
            queryset = queryset.filter(room=room)
        if room_type:
            queryset = queryset.filter(room_type=room_type)
        return queryset


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.created_at:%d %b %Y}"
