"""BELLA Ristorante views.

Server-side validation guards every order total and reservation slot.
"""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart, create_order_from_cart
from .forms import (
    CheckoutForm,
    ContactForm,
    DashboardCategoryForm,
    DashboardMenuItemForm,
    OrderStatusForm,
    ReservationForm,
    ReservationStatusForm,
)
from .models import Category, MenuItem, Order, Reservation

ORDER_SESSION_KEY = "bella_order_refs"
RESERVATION_SESSION_KEY = "bella_reservation_refs"


def _safe_next(request, fallback):
    candidate = request.POST.get("next") or request.GET.get("next")
    if candidate and url_has_allowed_host_and_scheme(
        candidate, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return candidate
    return fallback


def _remember(request, key, value):
    refs = request.session.get(key, [])
    if not isinstance(refs, list):
        refs = []
    if value not in refs:
        refs.append(value)
    request.session[key] = refs[-20:]


def _staff_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse('bella:login')}?next={request.get_full_path()}")
        if not (request.user.is_staff or request.user.is_superuser):
            raise Http404("Dashboard not found.")
        return view(request, *args, **kwargs)

    return wrapper


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
def home(request):
    featured = MenuItem.objects.filter(
        is_available=True, is_featured=True
    ).select_related("category")[:6]
    if len(featured) < 6:
        selected = [item.pk for item in featured]
        featured = list(featured) + list(
            MenuItem.objects.filter(is_available=True)
            .exclude(pk__in=selected)
            .select_related("category")[: 6 - len(selected)]
        )
    return render(
        request,
        "bella/home.html",
        {
            "featured_items": featured,
            "categories": Category.objects.filter(is_active=True).annotate(
                item_count=Count("items", filter=Q(items__is_available=True))
            ),
        },
    )


def menu(request):
    items = MenuItem.objects.filter(is_available=True).select_related("category")
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    diet = request.GET.get("diet", "")

    active_category = None
    if category_slug:
        active_category = Category.objects.filter(
            slug=category_slug, is_active=True
        ).first()
        if active_category:
            items = items.filter(category=active_category)
        else:
            category_slug = ""

    if query:
        items = items.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )
    if diet == "vegetarian":
        items = items.filter(is_vegetarian=True)
    elif diet == "spicy":
        items = items.filter(is_spicy=True)

    page = Paginator(items, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(
        request,
        "bella/menu.html",
        {
            "page_obj": page,
            "items": page.object_list,
            "active_category": active_category,
            "category_slug": category_slug,
            "query": query,
            "diet": diet,
            "result_count": page.paginator.count,
            "pagination_query": params.urlencode(),
        },
    )


def item_detail(request, slug):
    item = get_object_or_404(
        MenuItem.objects.select_related("category"), slug=slug, is_available=True
    )
    related = (
        MenuItem.objects.filter(category=item.category, is_available=True)
        .exclude(pk=item.pk)
        .select_related("category")[:3]
    )
    return render(request, "bella/item_detail.html", {"item": item, "related": related})


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you — we will reply very soon.")
            return redirect("bella:contact")
    else:
        form = ContactForm()
    return render(request, "bella/contact.html", {"form": form})


# ---------------------------------------------------------------------------
# Cart and ordering
# ---------------------------------------------------------------------------
def cart_detail(request):
    cart = Cart(request)
    return render(request, "bella/cart.html", {"cart": cart, "lines": cart.items()})


@require_POST
def cart_add(request):
    cart = Cart(request)
    item = get_object_or_404(MenuItem, pk=request.POST.get("item_id"), is_available=True)
    ok, message = cart.add(item, request.POST.get("quantity", 1))
    (messages.success if ok else messages.error)(request, message)
    return redirect(_safe_next(request, reverse("bella:cart")))


@require_POST
def cart_update(request):
    cart = Cart(request)
    updated = False
    for line in cart.items():
        raw = request.POST.get(f"quantity_{line['item'].pk}")
        if raw is not None:
            cart.set_quantity(line["item"].pk, raw)
            updated = True
    if updated:
        messages.success(request, "Your order was updated.")
    return redirect("bella:cart")


@require_POST
def cart_remove(request):
    Cart(request).remove(request.POST.get("item_id"))
    messages.success(request, "Dish removed from your order.")
    return redirect("bella:cart")


def checkout(request):
    cart = Cart(request)
    if not cart:
        messages.info(request, "Your order is empty — choose something from the menu.")
        return redirect("bella:menu")
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                ids = [line["item"].pk for line in cart.items()]
                available = {
                    item.pk
                    for item in MenuItem.objects.select_for_update()
                    .filter(pk__in=ids)
                    .order_by("pk")
                }
                if len(available) != len(ids):
                    messages.error(
                        request, "One of the dishes is no longer available. Please review your order."
                    )
                    return redirect("bella:cart")
                order = create_order_from_cart(cart, form.cleaned_data)
                cart.clear()
                _remember(request, ORDER_SESSION_KEY, order.number)
            return redirect(f"{order.get_absolute_url()}?placed=1")
    else:
        form = CheckoutForm()
    return render(
        request,
        "bella/checkout.html",
        {"form": form, "cart": cart, "lines": cart.items()},
    )


def order_detail(request, number):
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=number)
    refs = request.session.get(ORDER_SESSION_KEY, [])
    if not (request.user.is_staff or number in refs):
        raise Http404("Order not found.")
    return render(
        request,
        "bella/order_detail.html",
        {"order": order, "just_placed": request.GET.get("placed") == "1"},
    )


@require_POST
def order_cancel(request, number):
    order = get_object_or_404(Order, number=number)
    refs = request.session.get(ORDER_SESSION_KEY, [])
    if not (request.user.is_staff or number in refs):
        raise Http404("Order not found.")
    if not order.is_cancellable:
        messages.error(request, "This order can no longer be cancelled — please call us.")
    else:
        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        messages.success(request, "Your order was cancelled.")
    return redirect(order.get_absolute_url())


# ---------------------------------------------------------------------------
# Reservations
# ---------------------------------------------------------------------------
def reserve(request):
    if request.method == "POST":
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save()
            _remember(request, RESERVATION_SESSION_KEY, reservation.reference)
            messages.success(
                request,
                f"Reservation {reservation.reference} received. We will confirm by phone.",
            )
            return redirect(
                f"{reverse('bella:reservation_detail', args=[reservation.reference])}"
            )
    else:
        form = ReservationForm()
    return render(
        request,
        "bella/reserve.html",
        {"form": form, "today": None},
    )


def reservation_detail(request, reference):
    reservation = get_object_or_404(Reservation, reference=reference)
    refs = request.session.get(RESERVATION_SESSION_KEY, [])
    if not (request.user.is_staff or reference in refs):
        raise Http404("Reservation not found.")
    return render(request, "bella/reservation_detail.html", {"reservation": reservation})


# ---------------------------------------------------------------------------
# Accounts (shared auth) + dashboard
# ---------------------------------------------------------------------------
class BellaLoginView(LoginView):
    template_name = "bella/auth/login.html"

    def get_success_url(self):
        return _safe_next(self.request, reverse_lazy("bella:home"))


class BellaLogoutView(LogoutView):
    next_page = reverse_lazy("bella:home")


@login_required(login_url="bella:login")
def my_orders(request):
    refs = request.session.get(ORDER_SESSION_KEY, [])
    orders = Order.objects.filter(number__in=refs).prefetch_related("items")
    reservations = Reservation.objects.filter(
        reference__in=request.session.get(RESERVATION_SESSION_KEY, [])
    )
    return render(
        request,
        "bella/account.html",
        {"orders": orders, "reservations": reservations},
    )


@_staff_required
def dashboard(request):
    orders = Order.objects.prefetch_related("items")
    reservations = Reservation.objects.all()
    status_counts = {
        value: orders.filter(status=value).count()
        for value, _ in Order.Status.choices
    }
    top_count = max(status_counts.values(), default=0)
    status_chart = [
        {
            "label": label,
            "count": status_counts[value],
            "pct": round(status_counts[value] / top_count * 100) if top_count else 0,
        }
        for value, label in Order.Status.choices
    ]
    return render(
        request,
        "bella/dashboard/home.html",
        {
            "order_count": orders.count(),
            "pending_orders": orders.filter(status=Order.Status.PENDING).count(),
            "revenue": orders.exclude(status=Order.Status.CANCELLED).aggregate(
                total=Sum("total")
            )["total"]
            or 0,
            "reservation_count": reservations.count(),
            "upcoming": reservations.filter(
                status__in=[Reservation.Status.PENDING, Reservation.Status.CONFIRMED]
            )[:8],
            "recent_orders": orders[:8],
            "status_chart": status_chart,
        },
    )


@_staff_required
def dashboard_orders(request):
    orders = Order.objects.prefetch_related("items")
    status = request.GET.get("status", "")
    query = request.GET.get("q", "").strip()
    if status in Order.Status.values:
        orders = orders.filter(status=status)
    if query:
        orders = orders.filter(
            Q(number__icontains=query)
            | Q(full_name__icontains=query)
            | Q(phone__icontains=query)
            | Q(email__icontains=query)
        )
    page = Paginator(orders, 15).get_page(request.GET.get("page"))
    return render(
        request,
        "bella/dashboard/orders.html",
        {"orders": page.object_list, "page_obj": page, "status": status,
         "query": query, "statuses": Order.Status.choices},
    )


@_staff_required
def dashboard_order_detail(request, number):
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=number)
    return render(
        request,
        "bella/dashboard/order_detail.html",
        {"order": order, "form": OrderStatusForm(instance=order)},
    )


@_staff_required
@require_POST
def dashboard_order_status(request, number):
    order = get_object_or_404(Order, number=number)
    form = OrderStatusForm(request.POST, instance=order)
    if form.is_valid():
        form.save()
        messages.success(request, f"Order {order.number} updated.")
    else:
        messages.error(request, "Choose a valid status.")
    return redirect("bella:dashboard_order_detail", number=order.number)


@_staff_required
def dashboard_reservations(request):
    reservations = Reservation.objects.all()
    status = request.GET.get("status", "")
    date = request.GET.get("date", "")
    if status in Reservation.Status.values:
        reservations = reservations.filter(status=status)
    if date:
        reservations = reservations.filter(date=date)
    return render(
        request,
        "bella/dashboard/reservations.html",
        {
            "reservations": reservations,
            "status": status,
            "date": date,
            "statuses": Reservation.Status.choices,
        },
    )


@_staff_required
@require_POST
def dashboard_reservation_status(request, reference):
    reservation = get_object_or_404(Reservation, reference=reference)
    form = ReservationStatusForm(request.POST, instance=reservation)
    if form.is_valid():
        form.save()
        messages.success(request, f"Reservation {reservation.reference} updated.")
    else:
        messages.error(request, "Choose a valid status.")
    return redirect("bella:dashboard_reservations")


@_staff_required
def dashboard_menu(request):
    items = MenuItem.objects.select_related("category")
    query = request.GET.get("q", "").strip()
    if query:
        items = items.filter(
            Q(name__icontains=query)
            | Q(short_description__icontains=query)
            | Q(category__name__icontains=query)
        )
    return render(
        request,
        "bella/dashboard/menu.html",
        {"items": items, "query": query,
         "categories": Category.objects.annotate(item_total=Count("items"))},
    )


@_staff_required
def dashboard_item_form(request, pk=None):
    item = get_object_or_404(MenuItem, pk=pk) if pk else None
    if request.method == "POST":
        form = DashboardMenuItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Menu item saved.")
            return redirect("bella:dashboard_menu")
    else:
        form = DashboardMenuItemForm(instance=item)
    return render(
        request,
        "bella/dashboard/item_form.html",
        {"form": form, "item": item},
    )


@_staff_required
@require_POST
def dashboard_item_delete(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    item.delete()
    messages.success(request, "Menu item deleted.")
    return redirect("bella:dashboard_menu")


@_staff_required
def dashboard_category_form(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    if request.method == "POST":
        form = DashboardCategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category saved.")
            return redirect("bella:dashboard_menu")
    else:
        form = DashboardCategoryForm(instance=category)
    return render(
        request,
        "bella/dashboard/category_form.html",
        {"form": form, "category": category},
    )
