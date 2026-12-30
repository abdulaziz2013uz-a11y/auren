"""AUREN ECOMMERCE PRO — catalogue, orders and customer models."""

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
    image = models.ImageField(upload_to="store/categories/", blank=True)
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
        return f"{reverse('store:product_list')}?category={self.slug}"

    @property
    def product_count(self):
        return self.products.filter(is_active=True).count()


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
    )
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    sku = models.CharField(
        max_length=40,
        unique=True,
        help_text="Internal stock keeping unit, for example NX-AUD-001.",
    )
    short_description = models.CharField(
        max_length=200,
        help_text="One line shown on product cards.",
    )
    description = models.TextField(help_text="Full product description.")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    compare_at_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Original price. Leave empty when the product is not discounted.",
    )
    stock = models.PositiveIntegerField(default=0)
    cover_image = models.ImageField(upload_to="store/products/", blank=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Only active products appear in the storefront.",
    )
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_active", "-created_at"]),
            models.Index(fields=["category", "is_active"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name="store_product_price_non_negative",
            ),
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
        return reverse("store:product_detail", args=[self.slug])

    @property
    def is_in_stock(self):
        return self.stock > 0

    @property
    def is_low_stock(self):
        return 0 < self.stock <= 5

    @property
    def has_discount(self):
        return bool(
            self.compare_at_price and self.compare_at_price > self.price
        )

    @property
    def discount_percent(self):
        if not self.has_discount:
            return 0
        return round(
            (self.compare_at_price - self.price) / self.compare_at_price * 100
        )

    @property
    def gallery_images(self):
        """Cover image first, then uploaded gallery images."""
        items = []
        if self.cover_image:
            items.append({
                "image": self.cover_image,
                "alt_text": f"{self.name} product photo",
            })
        for image in self.images.all():
            items.append({
                "image": image.image,
                "alt_text": image.alt_text or f"{self.name} detail photo",
            })
        return items


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(upload_to="store/products/gallery/")
    alt_text = models.CharField(
        max_length=160,
        blank=True,
        help_text="Describe the image for screen readers and search engines.",
    )
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.alt_text or f"Image for {self.product.name}"


class CustomerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="store_profile",
    )
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile for {self.user.get_username()}"


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        PROCESSING = "processing", "Processing"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    # Ordered statuses used to render the tracking timeline.
    TRACKING_STATUSES = [
        Status.PENDING,
        Status.CONFIRMED,
        Status.PROCESSING,
        Status.SHIPPED,
        Status.DELIVERED,
    ]

    number = models.CharField(max_length=24, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="store_orders",
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    address = models.TextField()
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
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
            candidate = f"NX-{stamp}-{secrets.token_hex(5).upper()}"
            if not Order.objects.filter(number=candidate).exists():
                return candidate

    def get_absolute_url(self):
        return reverse("store:order_detail", args=[self.number])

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

    @property
    def status_index(self):
        try:
            return self.TRACKING_STATUSES.index(self.Status(self.status))
        except ValueError:
            return -1

    def tracking_steps(self):
        current = self.status_index
        steps = []
        for index, value in enumerate(self.TRACKING_STATUSES):
            steps.append({
                "value": value,
                "label": value.label,
                "done": index <= current,
                "current": index == current,
            })
        return steps


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )
    product_name = models.CharField(max_length=140)
    sku = models.CharField(max_length=40, blank=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name="store_orderitem_quantity_positive",
            ),
        ]

    def __str__(self):
        return f"{self.quantity} × {self.product_name}"

    def save(self, *args, **kwargs):
        self.line_total = (self.unit_price * self.quantity).quantize(MONEY)
        super().save(*args, **kwargs)


