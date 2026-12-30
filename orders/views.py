import json
import logging
import uuid

from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError, transaction
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import Order, OrderNotification, Project, Testimonial
from .order_notifications import deliver_order_notification


logger = logging.getLogger(__name__)

HOMEPAGE_PROJECT_LIMIT = 4


def error_404(request, exception=None):
    return render(request, "404.html", status=404)


def error_500(request):
    return render(request, "500.html", status=500)


def _homepage_projects():
    published = Project.objects.filter(is_published=True)
    projects = list(published.filter(is_featured=True)[:HOMEPAGE_PROJECT_LIMIT])
    if len(projects) < HOMEPAGE_PROJECT_LIMIT:
        selected = {project.pk for project in projects}
        for project in published.exclude(pk__in=selected):
            projects.append(project)
            if len(projects) == HOMEPAGE_PROJECT_LIMIT:
                break
    return projects


def robots_txt(request):
    """Allow crawling of the public site and point bots at the sitemap."""
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /shop/",
        "Disallow: /demos/luxora/cart/",
        "Disallow: /demos/luxora/checkout/",
        "Disallow: /demos/luxora/account/",
        "Disallow: /demos/luxora/dashboard/",
        "Disallow: /demos/bella/cart/",
        "Disallow: /demos/bella/checkout/",
        "Disallow: /demos/bella/account/",
        "Disallow: /demos/bella/dashboard/",
        "Disallow: /demos/grand-palace/dashboard/",
        "Disallow: /demos/grand-palace/bookings/",
        f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}",
        "",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


def home(request):
    return render(request, "orders/index.html", {
        "projects": _homepage_projects(),
        "project_total": Project.objects.filter(is_published=True).count(),
        "testimonials": Testimonial.objects.filter(is_published=True)[:6],
    })


def project_list(request):
    projects = Project.objects.filter(is_published=True)
    category = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()
    featured_only = request.GET.get("featured") == "1"

    if category in Project.Category.values:
        projects = projects.filter(category=category)
    else:
        category = ""
    if query:
        projects = projects.filter(
            Q(title__icontains=query)
            | Q(short_description__icontains=query)
            | Q(overview__icontains=query)
            | Q(technologies__icontains=query)
        )
    if featured_only:
        projects = projects.filter(is_featured=True)

    available_categories = [
        {"value": value, "label": label}
        for value, label in Project.Category.choices
        if Project.objects.filter(is_published=True, category=value).exists()
    ]

    return render(request, "orders/projects/list.html", {
        "projects": projects,
        "project_total": projects.count(),
        "categories": available_categories,
        "active_category": category,
        "query": query,
        "featured_only": featured_only,
    })


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.prefetch_related("screenshots"),
        slug=slug,
        is_published=True,
    )
    return render(request, "orders/projects/detail.html", {
        "project": project,
        "related_projects": list(project.related_projects),
    })


def privacy_policy(request):
    return render(request, "orders/privacy.html")


def terms_of_service(request):
    return render(request, "orders/terms.html")


@require_POST
def create_order(request):
    if request.content_type != "application/json":
        return JsonResponse({
            "success": False,
            "error": "Expected an application/json request.",
        }, status=415)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            "success": False,
            "error": "Invalid JSON request.",
        }, status=400)

    if not isinstance(data, dict):
        return JsonResponse({
            "success": False,
            "error": "The request body must be a JSON object.",
        }, status=400)

    order_fields = {}
    for field in ("name", "email", "phone", "service"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            return JsonResponse({
                "success": False,
                "error": {field: ["This field is required."]},
            }, status=400)
        order_fields[field] = value.strip()

    message = data.get("message", "")
    if message is None:
        message = ""
    if not isinstance(message, str):
        return JsonResponse({
            "success": False,
            "error": {"message": ["Enter a valid message."]},
        }, status=400)
    order_fields["message"] = message.strip()

    # Optional brief fields captured by the enquiry form. Older clients that
    # do not send them keep working and get empty values.
    optional_fields = {
        "company": 120,
        "package": 60,
        "budget": 60,
        "requirements": 4000,
    }
    for field, max_length in optional_fields.items():
        value = data.get(field, "")
        if value is None:
            value = ""
        if not isinstance(value, str):
            return JsonResponse({
                "success": False,
                "error": {field: ["Enter a valid value."]},
            }, status=400)
        value = value.strip()
        if len(value) > max_length:
            return JsonResponse({
                "success": False,
                "error": {field: [f"Keep this under {max_length} characters."]},
            }, status=400)
        order_fields[field] = value

    language = data.get("language")
    if language is None:
        accepted_language = request.headers.get("Accept-Language", "").lower()
        language = "en" if accepted_language.startswith("en") else "uz"
    if not isinstance(language, str) or language not in {"uz", "en"}:
        return JsonResponse({
            "success": False,
            "error": {"language": ["Choose Uzbek or English."]},
        }, status=400)

    key_header = request.headers.get("Idempotency-Key", "").strip()
    try:
        idempotency_key = uuid.UUID(key_header) if key_header else uuid.uuid4()
    except ValueError:
        return JsonResponse({
            "success": False,
            "error": {"idempotency_key": ["Invalid idempotency key."]},
        }, status=400)

    created = False
    order = None
    try:
        with transaction.atomic():
            notification = (
                OrderNotification.objects
                .select_related("order")
                .filter(idempotency_key=idempotency_key)
                .first()
            )
            if notification:
                order = notification.order
                if any(
                    getattr(order, field) != value
                    for field, value in order_fields.items()
                ):
                    return JsonResponse({
                        "success": False,
                        "error_code": "idempotency_conflict",
                        "error": "This idempotency key was already used for another order.",
                    }, status=409)
            else:
                order = Order(**order_fields)
                order.full_clean()
                order.save(force_insert=True)
                notification = OrderNotification.objects.create(
                    order=order,
                    idempotency_key=idempotency_key,
                )
                transaction.on_commit(
                    lambda notification_id=notification.pk: (
                        deliver_order_notification(notification_id)
                    ),
                    robust=True,
                )
                created = True
    except ValidationError as error:
        return JsonResponse({
            "success": False,
            "error": error.message_dict,
        }, status=400)
    except IntegrityError:
        try:
            notification = (
                OrderNotification.objects
                .select_related("order")
                .filter(idempotency_key=idempotency_key)
                .first()
            )
        except DatabaseError as error:
            logger.error(
                "Could not resolve an order idempotency conflict (error_type=%s).",
                type(error).__name__,
            )
            return JsonResponse({
                "success": False,
                "error": "The order could not be saved. Please try again.",
            }, status=500)

        if notification and any(
            getattr(notification.order, field) != value
            for field, value in order_fields.items()
        ):
            return JsonResponse({
                "success": False,
                "error_code": "idempotency_conflict",
                "error": "This idempotency key was already used for another order.",
            }, status=409)
        if notification is None:
            logger.error("Order persistence failed with an integrity conflict.")
            return JsonResponse({
                "success": False,
                "error": "The order could not be saved. Please try again.",
            }, status=500)
        order = notification.order
    except DatabaseError as error:
        logger.error(
            "Order persistence failed (error_type=%s).",
            type(error).__name__,
        )
        return JsonResponse({
            "success": False,
            "error": "The order could not be saved. Please try again.",
        }, status=500)

    success_message = (
        "Your order has been received successfully! We will contact you soon."
        if language == "en"
        else "Buyurtmangiz muvaffaqiyatli qabul qilindi! Tez orada siz bilan bog'lanamiz."
    )
    return JsonResponse({
        "success": True,
        "message": success_message,
        "order_id": order.pk,
        "duplicate": not created,
    }, status=201 if created else 200)
