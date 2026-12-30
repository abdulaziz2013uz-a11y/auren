import logging
from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDate
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart, create_order_from_cart
from .forms import (
    CheckoutForm,
    DashboardCategoryForm,
    DashboardProductForm,
    OrderStatusForm,
    ProfileForm,
    RegisterForm,
    StoreLoginForm,
)
from .models import Category, CustomerProfile, Order, OrderItem, Product

logger = logging.getLogger(__name__)

TRACKED_REVENUE_STATUSES = [
    Order.Status.CONFIRMED,
    Order.Status.PROCESSING,
    Order.Status.SHIPPED,
    Order.Status.DELIVERED,
]
ORDER_SESSION_KEY = "store_order_refs"
PRODUCTS_PER_PAGE = 12


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _safe_next(request, fallback):
    candidate = request.POST.get("next") or request.GET.get("next")
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return fallback


def _product_queryset():
    return (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("images")
    )


def _remember_order(request, order):
    refs = request.session.get(ORDER_SESSION_KEY, [])
    if not isinstance(refs, list):
        refs = []
    if order.number not in refs:
        refs.append(order.number)
    request.session[ORDER_SESSION_KEY] = refs[-20:]


def _can_view_order(request, order):
    if request.user.is_staff:
        return True
    if order.user_id and request.user.is_authenticated:
        return order.user_id == request.user.pk
    refs = request.session.get(ORDER_SESSION_KEY, [])
    return isinstance(refs, list) and order.number in refs


def _parse_price(value):
    if value in (None, ""):
        return None
    try:
        parsed = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return None
    if parsed < 0:
        return None
    return parsed.quantize(Decimal("0.01"))


# ---------------------------------------------------------------------------
# Storefront
# ---------------------------------------------------------------------------
def home(request):
    products = _product_queryset()
    featured = list(products.filter(is_featured=True)[:4])
    new_arrivals = list(products.order_by("-created_at")[:8])

    best_rows = (
        OrderItem.objects.filter(
            order__status__in=TRACKED_REVENUE_STATUSES,
            product__is_active=True,
        )
        .values("product")
        .annotate(sold=Sum("quantity"))
        .order_by("-sold")[:4]
    )
    ranking = {row["product"]: row["sold"] for row in best_rows}
    best_sellers = list(products.filter(pk__in=ranking.keys()))
    best_sellers.sort(key=lambda product: ranking.get(product.pk, 0), reverse=True)

    return render(request, "store/home.html", {
        "hero_product": products.filter(cover_image__gt="").first(),
        "editorial_product": products.filter(cover_image__gt="").last(),
        "featured_products": featured,
        "new_arrivals": new_arrivals,
        "best_sellers": best_sellers,
        "categories": Category.objects.filter(is_active=True).annotate(
            active_products=Count(
                "products", filter=Q(products__is_active=True)
            )
        ),
        "product_total": products.count(),
    })


def product_list(request):
    products = _product_queryset()
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    min_price = _parse_price(request.GET.get("min_price"))
    max_price = _parse_price(request.GET.get("max_price"))
    availability = request.GET.get("availability", "")
    sort = request.GET.get("sort", "newest")

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
            | Q(sku__icontains=query)
        )
    active_category = None
    if category_slug:
        active_category = Category.objects.filter(
            slug=category_slug, is_active=True
        ).first()
        if active_category:
            products = products.filter(category=active_category)
        else:
            category_slug = ""
    if min_price is not None:
        products = products.filter(price__gte=min_price)
    if max_price is not None:
        products = products.filter(price__lte=max_price)
    if availability == "in_stock":
        products = products.filter(stock__gt=0)
    elif availability == "on_sale":
        products = products.filter(
            compare_at_price__isnull=False, compare_at_price__gt=F("price")
        )

    sort_map = {
        "newest": "-created_at",
        "price_asc": "price",
        "price_desc": "-price",
        "name": "name",
        "popular": "-stock",
    }
    products = products.order_by(sort_map.get(sort, "-created_at"))

    from django.core.paginator import Paginator

    paginator = Paginator(products, PRODUCTS_PER_PAGE)
    page = paginator.get_page(request.GET.get("page"))

    filter_query = request.GET.copy()
    filter_query.pop("page", None)

    return render(request, "store/product_list.html", {
        "page_obj": page,
        "products": page.object_list,
        "categories": Category.objects.filter(is_active=True),
        "active_category": active_category,
        "query": query,
        "category_slug": category_slug,
        "min_price": request.GET.get("min_price", ""),
        "max_price": request.GET.get("max_price", ""),
        "availability": availability,
        "sort": sort,
        "result_count": paginator.count,
        "pagination_query": filter_query.urlencode(),
        "sort_options": [
            ("newest", "Newest arrivals"),
            ("price_asc", "Price: low to high"),
            ("price_desc", "Price: high to low"),
            ("name", "Name: A to Z"),
            ("popular", "Availability"),
        ],
    })


def product_detail(request, slug):
    product = get_object_or_404(
        _product_queryset().prefetch_related("images"),
        slug=slug,
    )
    related = list(
        _product_queryset()
        .filter(category=product.category)
        .exclude(pk=product.pk)[:4]
    )
    if len(related) < 4:
        filler = _product_queryset().exclude(
            pk__in=[product.pk, *[item.pk for item in related]]
        )[: 4 - len(related)]
        related.extend(filler)
    return render(request, "store/product_detail.html", {
        "product": product,
        "gallery": product.gallery_images,
        "related_products": related,
    })


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------
def cart_detail(request):
    cart = Cart(request)
    return render(request, "store/cart.html", {
        "cart": cart,
        "items": cart.items(),
    })


@require_POST
def cart_add(request):
    cart = Cart(request)
    product = get_object_or_404(Product, pk=request.POST.get("product_id"), is_active=True)
    quantity = request.POST.get("quantity", 1)
    added, message = cart.add(product, quantity)
    if added:
        messages.success(request, message)
    else:
        messages.error(request, message)
    return redirect(_safe_next(request, reverse("store:cart")))


@require_POST
def cart_update(request):
    cart = Cart(request)
    updated = False
    if request.POST.get("remove_id"):
        product = Product.objects.filter(pk=request.POST["remove_id"]).first()
        if product:
            cart.remove(product)
            messages.success(request, f"{product.name} was removed from your cart.")
        return redirect("store:cart")

    for product in cart.products():
        raw = request.POST.get(f"quantity_{product.pk}")
        if raw is None:
            continue
        ok, message = cart.set_quantity(product, raw)
        updated = True
        if not ok:
            messages.warning(request, message)
    if updated:
        messages.success(request, "Your cart was updated.")
    return redirect("store:cart")


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    cart.remove_by_id(product_id)
    messages.success(request, "Item removed from your cart.")
    return redirect("store:cart")


# ---------------------------------------------------------------------------
# Checkout
# ---------------------------------------------------------------------------
def checkout(request):
    cart = Cart(request)
    if not cart:
        messages.info(request, "Your cart is empty. Add a product before checkout.")
        return redirect("store:cart")

    if request.method == "POST":
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                product_ids = [item["product"].pk for item in cart.items()]
                locked = {
                    product.pk: product
                    for product in Product.objects.select_for_update()
                    .filter(pk__in=product_ids)
                    .order_by("pk")
                }
                problems = []
                for item in cart.items():
                    product = locked.get(item["product"].pk)
                    if not product or not product.is_active:
                        problems.append(
                            f"{item['product'].name} is no longer available."
                        )
                    elif product.stock < item["quantity"]:
                        problems.append(
                            f"Only {product.stock} × {product.name} remain in stock."
                        )
                if problems:
                    for problem in problems:
                        messages.error(request, problem)
                    return render(request, "store/checkout.html", {
                        "form": form,
                        "cart": cart,
                        "items": cart.items(),
                        "stock_problem": True,
                    })

                order = create_order_from_cart(
                    cart,
                    form.cleaned_data,
                    user=request.user if request.user.is_authenticated else None,
                )
                for item in order.items.all():
                    Product.objects.filter(pk=item.product_id).update(
                        stock=F("stock") - item.quantity
                    )
                cart.clear()
                _remember_order(request, order)

            if request.user.is_authenticated:
                profile, _ = CustomerProfile.objects.get_or_create(
                    user=request.user
                )
                profile.phone = form.cleaned_data["phone"]
                profile.address = form.cleaned_data["address"]
                profile.save(update_fields=["phone", "address"])

            logger.info("Store order %s created", order.number)
            return redirect(f"{order.get_absolute_url()}?placed=1")
    else:
        form = CheckoutForm(user=request.user)

    return render(request, "store/checkout.html", {
        "form": form,
        "cart": cart,
        "items": cart.items(),
    })


def order_detail(request, number):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        number=number,
    )
    if not _can_view_order(request, order):
        raise Http404("Order not found.")
    just_placed = request.GET.get("placed") == "1"
    return render(request, "store/order_detail.html", {
        "order": order,
        "just_placed": just_placed,
        "tracking_steps": order.tracking_steps(),
    })


@require_POST
@login_required
def order_cancel(request, number):
    order = get_object_or_404(Order, number=number, user=request.user)
    if not order.is_cancellable:
        messages.error(request, "This order can no longer be cancelled.")
        return redirect(order.get_absolute_url())
    with transaction.atomic():
        order.status = Order.Status.CANCELLED
        order.save(update_fields=["status", "updated_at"])
        for item in order.items.all():
            if item.product_id:
                Product.objects.filter(pk=item.product_id).update(
                    stock=F("stock") + item.quantity
                )
    messages.success(request, f"Order {order.number} was cancelled.")
    return redirect(order.get_absolute_url())


# ---------------------------------------------------------------------------
# Customer accounts
# ---------------------------------------------------------------------------
def register(request):
    if request.user.is_authenticated:
        return redirect("store:account")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            CustomerProfile.objects.create(user=user)
            login(request, user)
            messages.success(
                request,
                "Welcome to AUREN STUDIO. Your account is ready.",
            )
            return redirect(_safe_next(request, reverse("store:account")))
    else:
        form = RegisterForm()
    return render(request, "store/auth/register.html", {"form": form})


class StoreLoginView(LoginView):
    template_name = "store/auth/login.html"
    authentication_form = StoreLoginForm

    def get_success_url(self):
        return _safe_next(self.request, reverse_lazy("store:account"))

    def form_valid(self, form):
        messages.success(self.request, "Signed in successfully.")
        return super().form_valid(form)


class StoreLogoutView(LogoutView):
    next_page = reverse_lazy("store:home")


@login_required
def account(request):
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user, profile=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile was updated.")
            return redirect("store:account")
    else:
        form = ProfileForm(instance=request.user, profile=profile)
    return render(request, "store/account/account.html", {
        "form": form,
        "profile": profile,
        "orders": orders[:5],
        "order_count": orders.count(),
    })


@login_required
def order_history(request):
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items")
        .order_by("-created_at")
    )
    return render(request, "store/account/orders.html", {"orders": orders})


# ---------------------------------------------------------------------------
# Staff dashboard
# ---------------------------------------------------------------------------
def _staff_required(view):
    from functools import wraps

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(
                f"{reverse('store:login')}?next={request.get_full_path()}"
            )
        if not (request.user.is_staff or request.user.is_superuser):
            raise Http404("Dashboard not found.")
        return view(request, *args, **kwargs)

    return wrapper


@_staff_required
def dashboard_home(request):
    orders = Order.objects.all()
    revenue = (
        orders.filter(status__in=TRACKED_REVENUE_STATUSES)
        .aggregate(total=Sum("total"))["total"]
        or Decimal("0.00")
    )
    today = timezone.localdate()
    start = today - timedelta(days=6)
    daily_rows = (
        orders.filter(created_at__date__gte=start)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(revenue=Sum("total"), count=Count("id"))
        .order_by("day")
    )
    daily_map = {row["day"]: row for row in daily_rows}
    daily = []
    peak = Decimal("1.00")
    for offset in range(7):
        day = start + timedelta(days=offset)
        row = daily_map.get(day)
        amount = (row["revenue"] if row else 0) or Decimal("0.00")
        peak = max(peak, amount)
        daily.append({"day": day, "revenue": amount, "count": row["count"] if row else 0})
    for row in daily:
        row["height"] = max(4, round(float(row["revenue"] / peak * 100)))

    top_products = (
        OrderItem.objects.filter(order__status__in=TRACKED_REVENUE_STATUSES)
        .values("product_name")
        .annotate(units=Sum("quantity"), revenue=Sum("line_total"))
        .order_by("-units")[:5]
    )

    return render(request, "store/dashboard/home.html", {
        "revenue": revenue,
        "order_count": orders.count(),
        "pending_count": orders.filter(status=Order.Status.PENDING).count(),
        "customer_count": orders.exclude(user=None).values("user").distinct().count(),
        "product_count": Product.objects.count(),
        "low_stock": Product.objects.filter(stock__lte=5).order_by("stock")[:6],
        "recent_orders": orders.prefetch_related("items")[:8],
        "top_products": top_products,
        "daily": daily,
        "status_counts": {
            value: orders.filter(status=value).count()
            for value, _ in Order.Status.choices
        },
    })


@_staff_required
def dashboard_orders(request):
    orders = Order.objects.prefetch_related("items")
    status = request.GET.get("status", "").strip()
    query = request.GET.get("q", "").strip()
    if status in Order.Status.values:
        orders = orders.filter(status=status)
    if query:
        orders = orders.filter(
            Q(number__icontains=query)
            | Q(full_name__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
        )
    from django.core.paginator import Paginator

    page = Paginator(orders, 15).get_page(request.GET.get("page"))
    return render(request, "store/dashboard/orders.html", {
        "page_obj": page,
        "orders": page.object_list,
        "status": status,
        "query": query,
        "statuses": Order.Status.choices,
        "status_counts": {
            value: Order.objects.filter(status=value).count()
            for value, _ in Order.Status.choices
        },
    })


@_staff_required
def dashboard_order_detail(request, number):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), number=number
    )
    status_form = OrderStatusForm(instance=order)
    return render(request, "store/dashboard/order_detail.html", {
        "order": order,
        "status_form": status_form,
        "tracking_steps": order.tracking_steps(),
    })


@_staff_required
@require_POST
def dashboard_order_status(request, number):
    order = get_object_or_404(Order, number=number)
    form = OrderStatusForm(request.POST, instance=order)
    if form.is_valid():
        form.save()
        messages.success(request, f"Order {order.number} marked as {order.get_status_display()}.")
    else:
        messages.error(request, "Choose a valid order status.")
    return redirect("store:dashboard_order_detail", number=order.number)


@_staff_required
def dashboard_products(request):
    products = Product.objects.select_related("category")
    query = request.GET.get("q", "").strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(sku__icontains=query)
        )
    return render(request, "store/dashboard/products.html", {
        "products": products,
        "query": query,
    })


@_staff_required
def dashboard_product_form(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    if request.method == "POST":
        form = DashboardProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            saved = form.save()
            messages.success(request, f"{saved.name} was saved.")
            return redirect("store:dashboard_product_edit", pk=saved.pk)
    else:
        form = DashboardProductForm(instance=product)
    return render(request, "store/dashboard/product_form.html", {
        "form": form,
        "product": product,
        "gallery": product.images.all() if product else [],
    })


@_staff_required
@require_POST
def dashboard_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    name = product.name
    product.delete()
    messages.success(request, f"{name} was deleted. Past orders keep their history.")
    return redirect("store:dashboard_products")


@_staff_required
@require_POST
def dashboard_product_images(request, pk):
    from .models import ProductImage

    product = get_object_or_404(Product, pk=pk)
    if request.POST.get("delete_image"):
        ProductImage.objects.filter(
            pk=request.POST["delete_image"], product=product
        ).delete()
        messages.success(request, "Image removed.")
        return redirect("store:dashboard_product_edit", pk=product.pk)

    files = request.FILES.getlist("images")
    uploaded = 0
    for index, file in enumerate(files[:10]):
        ProductImage.objects.create(
            product=product,
            image=file,
            alt_text=f"{product.name} photo",
            display_order=product.images.count() + index,
        )
        uploaded += 1
    if uploaded:
        messages.success(request, f"{uploaded} image(s) uploaded.")
    else:
        messages.error(request, "Choose at least one image to upload.")
    return redirect("store:dashboard_product_edit", pk=product.pk)


@_staff_required
def dashboard_categories(request):
    return render(request, "store/dashboard/categories.html", {
        "categories": Category.objects.annotate(
            product_total=Count("products")
        ),
    })


@_staff_required
def dashboard_category_form(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    if request.method == "POST":
        form = DashboardCategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category saved.")
            return redirect("store:dashboard_categories")
    else:
        form = DashboardCategoryForm(instance=category)
    return render(request, "store/dashboard/category_form.html", {
        "form": form,
        "category": category,
    })


@_staff_required
@require_POST
def dashboard_category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if category.products.exists():
        messages.error(
            request,
            "This category still contains products. Move or delete them first.",
        )
        return redirect("store:dashboard_categories")
    category.delete()
    messages.success(request, "Category deleted.")
    return redirect("store:dashboard_categories")


@_staff_required
def dashboard_customers(request):
    from django.contrib.auth import get_user_model

    customers = (
        get_user_model().objects.filter(is_staff=False)
        .annotate(
            order_total=Count("store_orders", distinct=True),
            spend=Sum("store_orders__total"),
        )
        .order_by("-date_joined")
    )
    query = request.GET.get("q", "").strip()
    if query:
        customers = customers.filter(
            Q(username__icontains=query)
            | Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
        )
    return render(request, "store/dashboard/customers.html", {
        "customers": customers,
        "query": query,
    })
