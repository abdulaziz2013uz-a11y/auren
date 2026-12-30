from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Order(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    service = models.CharField(max_length=100)
    company = models.CharField(max_length=120, blank=True)
    package = models.CharField(max_length=60, blank=True)
    budget = models.CharField(max_length=60, blank=True)
    message = models.TextField(blank=True)
    requirements = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.service}"

    class Meta:
        ordering = ['-created_at']


class OrderNotification(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SENDING = "sending", "Sending"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="telegram_notification",
    )
    idempotency_key = models.UUIDField(unique=True)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    attempt_count = models.PositiveIntegerField(default=0)
    last_attempt_at = models.DateTimeField(null=True, blank=True)
    last_error_code = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]


class Project(models.Model):
    class Category(models.TextChoices):
        BUSINESS = "business", "Business Website"
        LANDING = "landing", "Landing Page"
        ECOMMERCE = "ecommerce", "E-Commerce Platform"
        RESTAURANT = "restaurant", "Restaurant & Cafe"
        PORTFOLIO = "portfolio", "Portfolio Website"
        DJANGO = "django", "Custom Django Application"
        WEBAPP = "webapp", "Web Application"
        TELEGRAM = "telegram", "Telegram Bot"
        OTHER = "other", "Other"

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    client_name = models.CharField(
        max_length=120,
        blank=True,
        help_text="Optional. Leave empty to keep the client private.",
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.BUSINESS,
        db_index=True,
    )
    cover_image = models.ImageField(
        upload_to="projects/covers/",
        blank=True,
        help_text="Large cover image shown on project cards and the case study header.",
    )
    short_description = models.CharField(
        max_length=250,
        help_text="One or two sentences shown on the project card.",
    )
    overview = models.TextField(
        help_text="Project overview shown at the top of the case study.",
    )
    client_requirements = models.TextField(
        blank=True,
        help_text="What the client asked for. Separate paragraphs with a blank line.",
    )
    solution = models.TextField(
        blank=True,
        help_text="How AUREN delivered the project. Separate paragraphs with a blank line.",
    )
    technologies = models.CharField(
        max_length=300,
        blank=True,
        help_text="Comma separated, for example: Django, PostgreSQL, HTML, CSS.",
    )
    completed_at = models.DateField(
        default=timezone.localdate,
        help_text="Month and day are not displayed — only the month and year.",
    )
    live_url = models.URLField(
        blank=True,
        help_text="Public live demo or production website URL.",
    )
    demo_url = models.CharField(
        max_length=200,
        blank=True,
        help_text="Internal demo path, e.g. /demos/luxora/. Used when live_url is empty.",
    )
    github_url = models.URLField(
        blank=True,
        help_text="Optional public source code URL.",
    )
    is_featured = models.BooleanField(
        default=False,
        help_text="Featured projects appear first on the homepage.",
    )
    is_published = models.BooleanField(
        default=True,
        help_text="Publish this project on the public website.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-completed_at", "-created_at"]
        indexes = [
            models.Index(fields=["is_published", "is_featured"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._build_unique_slug()
        super().save(*args, **kwargs)

    def _build_unique_slug(self):
        base_slug = slugify(self.title)[:170] or "project"
        candidate = base_slug
        counter = 2
        while Project.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
            candidate = f"{base_slug}-{counter}"
            counter += 1
        return candidate

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.slug])

    @property
    def tech_list(self):
        return [item.strip() for item in self.technologies.split(",") if item.strip()][:10]

    @property
    def demo_href(self):
        """External live URL when set, otherwise the internal demo path."""
        return self.live_url or self.demo_url

    @property
    def completion_label(self):
        return self.completed_at.strftime("%B %Y") if self.completed_at else ""

    @property
    def related_projects(self):
        related = Project.objects.filter(
            is_published=True,
            category=self.category,
        ).exclude(pk=self.pk)[:3]
        if related:
            return related
        return Project.objects.filter(is_published=True).exclude(pk=self.pk)[:3]


class ProjectScreenshot(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="screenshots",
    )
    image = models.ImageField(upload_to="projects/screenshots/")
    caption = models.CharField(max_length=160, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"Screenshot for {self.project.title}"


class Testimonial(models.Model):
    client_name = models.CharField(max_length=120)
    company = models.CharField(
        max_length=140,
        blank=True,
        help_text="Optional company or role shown under the client name.",
    )
    quote = models.TextField(help_text="The client's review in their own words.")
    rating = models.PositiveSmallIntegerField(
        default=5,
        choices=[(value, f"{value} / 5") for value in range(1, 6)],
    )
    is_published = models.BooleanField(
        default=True,
        help_text="Publish this review on the public website.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.client_name} — {self.rating}/5"

    @property
    def stars(self):
        return range(self.rating)