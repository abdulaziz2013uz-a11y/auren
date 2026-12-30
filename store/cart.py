"""Session-backed shopping cart.

Prices are never stored in the session. The cart only keeps product ids and
quantities, so totals are always recalculated from the database.
"""

from decimal import Decimal

from django.db.models import Prefetch

from .models import Order, Product

CART_SESSION_KEY = "store_cart"
MAX_QUANTITY_PER_ITEM = 20
FREE_SHIPPING_THRESHOLD = Decimal("150.00")
STANDARD_SHIPPING_FEE = Decimal("9.90")


class Cart:
    def __init__(self, request):
        self.session = request.session
        data = self.session.get(CART_SESSION_KEY)
        if not isinstance(data, dict):
            data = {}
        self.data = data

    # -- persistence -----------------------------------------------------
    def _save(self):
        self.session[CART_SESSION_KEY] = self.data
        self.session.modified = True

    def clear(self):
        self.session[CART_SESSION_KEY] = {}
        self.session.modified = True
        self.data = {}

    # -- accessors -------------------------------------------------------
    def __len__(self):
        return sum(self.data.values())

    def __bool__(self):
        return bool(self.data)

    @property
    def product_ids(self):
        return [int(pk) for pk in self.data if str(pk).isdigit()]

    def products(self):
        return (
            Product.objects.filter(pk__in=self.product_ids, is_active=True)
            .select_related("category")
            .prefetch_related(
                Prefetch("images"),
            )
        )

    def items(self):
        products = {product.pk: product for product in self.products()}
        items = []
        for raw_id, quantity in self.data.items():
            try:
                product = products[int(raw_id)]
            except (KeyError, ValueError):
                continue
            quantity = min(int(quantity), product.stock)
            if quantity < 1:
                continue
            line_total = (product.price * quantity).quantize(Decimal("0.01"))
            items.append({
                "product": product,
                "quantity": quantity,
                "line_total": line_total,
            })
        return items

    @property
    def count(self):
        return sum(item["quantity"] for item in self.items())

    @property
    def subtotal(self):
        total = sum(
            (item["line_total"] for item in self.items()),
            Decimal("0.00"),
        )
        return total.quantize(Decimal("0.01"))

    @property
    def shipping_fee(self):
        if not self.data or self.subtotal >= FREE_SHIPPING_THRESHOLD:
            return Decimal("0.00")
        return STANDARD_SHIPPING_FEE

    @property
    def total(self):
        return (self.subtotal + self.shipping_fee).quantize(Decimal("0.01"))

    @property
    def free_shipping_remaining(self):
        remaining = FREE_SHIPPING_THRESHOLD - self.subtotal
        return max(remaining, Decimal("0.00"))

    @property
    def shipping_threshold(self):
        return FREE_SHIPPING_THRESHOLD

    # -- mutations -------------------------------------------------------
    def add(self, product, quantity=1):
        """Add a product, never exceeding available stock.

        Returns (added, message). `added` is False when stock is exhausted.
        """
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            quantity = 0
        if quantity < 1:
            return False, "Choose a quantity of at least 1."
        if not product.is_active:
            return False, "This product is no longer available."
        if product.stock < 1:
            return False, "This product is currently out of stock."

        key = str(product.pk)
        current = int(self.data.get(key, 0))
        desired = current + quantity
        allowed = min(desired, product.stock, MAX_QUANTITY_PER_ITEM)
        if allowed == current:
            return False, "You already have all available stock in your cart."
        self.data[key] = allowed
        self._save()
        return True, f"{product.name} was added to your cart."

    def set_quantity(self, product, quantity):
        """Set an absolute quantity, capped by stock. Zero removes the item."""
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return False, "Enter a valid quantity."
        if quantity < 0:
            return False, "Enter a valid quantity."
        if quantity == 0:
            self.remove(product)
            return True, f"{product.name} was removed from your cart."
        if quantity > product.stock:
            quantity = product.stock
        quantity = min(quantity, MAX_QUANTITY_PER_ITEM)
        if quantity < 1:
            self.remove(product)
            return False, "This product is out of stock and was removed."
        self.data[str(product.pk)] = quantity
        self._save()
        return True, "Your cart was updated."

    def remove(self, product):
        self.data.pop(str(product.pk), None)
        self._save()

    def remove_by_id(self, product_id):
        self.data.pop(str(product_id), None)
        self._save()


def create_order_from_cart(cart, data, user=None):
    """Create an order with server-side pricing and stock reservation.

    The caller must wrap this in a transaction with the relevant products
    locked, otherwise concurrent checkouts could oversell stock.
    """
    items = cart.items()
    subtotal = cart.subtotal
    shipping = cart.shipping_fee
    order = Order.objects.create(
        user=user,
        full_name=data["full_name"],
        email=data["email"],
        phone=data["phone"],
        address=data["address"],
        notes=data.get("notes", ""),
        subtotal=subtotal,
        shipping_fee=shipping,
        total=(subtotal + shipping).quantize(Decimal("0.01")),
    )
    for item in items:
        product = item["product"]
        order.items.create(
            product=product,
            product_name=product.name,
            sku=product.sku,
            unit_price=product.price,
            quantity=item["quantity"],
        )
    return order
