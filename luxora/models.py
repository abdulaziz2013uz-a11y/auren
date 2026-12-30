"""LUXORA — premium fashion store data models.

This app is intentionally independent from the AUREN agency `orders` app and
from the earlier `store` demo boutique. Its tables are prefixed ``luxora_`` and
all order numbers are prefixed ``LX-``.
"""

import secrets
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

MONEY = Decimal("0.01")


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="luxora/categories/", blank=True)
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
        return f"{reverse('luxora:shop')}?category={self.slug}"

    @property
    def product_count(self):
        return self.products.filter(is_active=True).count()


class Product(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    sku = models.CharField(max_length=40, unique=True)
    brand = models.CharField(max_length=80, default="LUXORA Atelier")
    short_description = models.CharField(
        max_length=200, help_text="One line shown on product cards."
    )
    description = models.TextField(help_text="Full product description.")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Regular selling price.",
    )
    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Optional reduced price. Leave empty when not on sale.",
    )
    stock = models.PositiveIntegerField(default=0)
    cover_image = models.ImageField(upload_to="luxora/products/", blank=True)
    sizes = models.CharField(
        max_length=120,
        blank=True,
        help_text="Comma separated, for example: XS, S, M, L, XL.",
    )
    colors = models.CharField(
        max_length=160,
        blank=True,
        help_text="Comma separated, for example: Ivory, Black, Camel.",
    )
    is_featured = models.BooleanField(
        default=False, help_text="Featured products appear on the homepage."
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "-created_at"]),
            models.Index(fields=["category", "is_active"]),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:150] or "product"
            candidate = base
            counter = 2
            while Product.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("luxora:product_detail", args=[self.slug])

    @property
    def is_on_sale(self):
        return bool(self.discount_price and self.discount_price < self.price)

    @property
    def effective_price(self):
        return self.discount_price if self.is_on_sale else self.price

    @property
    def discount_percent(self):
        if not self.is_on_sale:
            return 0
        return round((self.price - self.discount_price) / self.price * 100)

    @property
    def is_in_stock(self):
        return self.stock > 0

    @property
    def is_low_stock(self):
        return 0 < self.stock <= 5

    @property
    def size_list(self):
        return [item.strip() for item in self.sizes.split(",") if item.strip()]

    @property
    def color_list(self):
        return [item.strip() for item in self.colors.split(",") if item.strip()]

    @property
    def gallery_images(self):
        items = []
        if self.cover_image:
            items.append(
                {"image": self.cover_image, "alt_text": f"{self.name} product photo"}
            )
        for image in self.images.all():
            items.append(
                {
                    "image": image.image,
                    "alt_text": image.alt_text or f"{self.name} detail photo",
                }
            )
        return items


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="luxora/products/gallery/")
    alt_text = models.CharField(max_length=160, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.alt_text or f"Image for {self.product.name}"


class CustomerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="luxora_profile",
    )
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"LUXORA profile for {self.user.get_username()}"


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        PROCESSING = "processing", "Processing"
        SHIPPED = "shipped", "Shipped"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    TRACKING_STATUSES = [
        Status.PENDING,
        Status.CONFIRMED,
        Status.PROCESSING,
        Status.SHIPPED,
        Status.COMPLETED,
    ]

    number = models.CharField(max_length=24, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="luxora_orders",
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    address = models.TextField()
    city = models.CharField(max_length=80, blank=True)
    notes = models.TextField(blank=True)
    payment_method = models.CharField(
        max_length=20, default="cash_on_delivery", editable=False
    )
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_fee = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "-created_at"])]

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
            candidate = f"LX-{stamp}-{secrets.token_hex(4).upper()}"
            if not Order.objects.filter(number=candidate).exists():
                return candidate

    def get_absolute_url(self):
        return reverse("luxora:order_detail", args=[self.number])

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def is_cancellable(self):
        return self.status in {
            self.Status.PENDING,
            self.Status.CONFIRMED,
            self.Status.PROCESSING,
        }

    def tracking_steps(self):
        try:
            current = self.TRACKING_STATUSES.index(self.Status(self.status))
        except ValueError:
            current = -1
        return [
            {
                "value": value,
                "label": value.label,
                "done": index <= current,
                "current": index == current,
            }
            for index, value in enumerate(self.TRACKING_STATUSES)
        ]


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )
    product_name = models.CharField(max_length=140)
    sku = models.CharField(max_length=40, blank=True)
    size = models.CharField(max_length=20, blank=True)
    color = models.CharField(max_length=40, blank=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.quantity} × {self.product_name}"

    def save(self, *args, **kwargs):
        self.line_total = (self.unit_price * self.quantity).quantize(MONEY)
        super().save(*args, **kwargs)


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.email


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=160)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.subject}"
