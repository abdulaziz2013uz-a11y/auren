"""BELLA Ristorante — restaurant ordering and reservations.

Independent demo app. Tables are prefixed ``bella_`` and order numbers use the
``BN-`` prefix so demo data never mixes with AUREN agency orders.
"""

import secrets
from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

MONEY = Decimal("0.01")


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="bella/categories/", blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)[:90] or "category"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('bella:menu')}?category={self.slug}"


class MenuItem(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="items"
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    short_description = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    image = models.ImageField(upload_to="bella/menu/", blank=True)
    allergens = models.CharField(
        max_length=200, blank=True, help_text="Comma separated, e.g. gluten, dairy."
    )
    is_vegetarian = models.BooleanField(default=False)
    is_spicy = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category__display_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:130] or "dish"
            candidate = base
            counter = 2
            while MenuItem.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("bella:item_detail", args=[self.slug])

    @property
    def allergen_list(self):
        return [item.strip() for item in self.allergens.split(",") if item.strip()]


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Received"
        CONFIRMED = "confirmed", "Confirmed"
        PREPARING = "preparing", "In the kitchen"
        READY = "ready", "Ready"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    class Service(models.TextChoices):
        DELIVERY = "delivery", "Delivery"
        PICKUP = "pickup", "Collection"

    number = models.CharField(max_length=24, unique=True, editable=False)
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    service = models.CharField(
        max_length=10, choices=Service.choices, default=Service.DELIVERY
    )
    address = models.TextField(blank=True)
    requested_for = models.TimeField(
        null=True, blank=True, help_text="Preferred delivery or collection time."
    )
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    subtotal = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(
        max_digits=6, decimal_places=2, default=Decimal("0.00")
    )
    total = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.number} — {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self._generate_number()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_number():
        stamp = timezone.localdate().strftime("%Y%m%d")
        while True:
            candidate = f"BN-{stamp}-{secrets.token_hex(3).upper()}"
            if not Order.objects.filter(number=candidate).exists():
                return candidate

    def get_absolute_url(self):
        return reverse("bella:order_detail", args=[self.number])

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def is_cancellable(self):
        return self.status in {self.Status.PENDING, self.Status.CONFIRMED}


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )
    item_name = models.CharField(max_length=120)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    line_total = models.DecimalField(max_digits=9, decimal_places=2)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.quantity} × {self.item_name}"

    def save(self, *args, **kwargs):
        self.line_total = (self.unit_price * self.quantity).quantize(MONEY)
        super().save(*args, **kwargs)


class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Requested"
        CONFIRMED = "confirmed", "Confirmed"
        SEATED = "seated", "Seated"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No show"

    reference = models.CharField(max_length=18, unique=True, editable=False)
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    date = models.DateField()
    time = models.TimeField()
    guests = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)]
    )
    occasion = models.CharField(max_length=80, blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]
        constraints = [
            # A cancelled reservation must not block the same guest from
            # booking that slot again, so only live bookings are unique.
            models.UniqueConstraint(
                fields=["date", "time", "full_name"],
                condition=~models.Q(status="cancelled"),
                name="bella_unique_reservation_slot",
            )
        ]

    def __str__(self):
        return f"{self.reference} — {self.full_name}, {self.date} {self.time}"

    def save(self, *args, **kwargs):
        if not self.reference:
            stamp = timezone.localdate().strftime("%y%m%d")
            while True:
                candidate = f"BR-{stamp}-{secrets.token_hex(2).upper()}"
                if not Reservation.objects.filter(reference=candidate).exists():
                    self.reference = candidate
                    break
        super().save(*args, **kwargs)

    @property
    def is_upcoming(self):
        return self.date >= timezone.localdate()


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
