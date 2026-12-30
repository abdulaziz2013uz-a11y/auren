"""Session-backed shopping cart for LUXORA.

Only product ids, quantities and selected options are kept in the session.
Prices are always recalculated from the database, so a tampered session can
never change what a customer is charged.
"""

from decimal import Decimal

from .models import Order, Product

CART_SESSION_KEY = "luxora_cart"
MAX_QUANTITY_PER_LINE = 10
FREE_SHIPPING_THRESHOLD = Decimal("300.00")
STANDARD_SHIPPING_FEE = Decimal("15.00")


class Cart:
    def __init__(self, request):
        self.session = request.session
        data = self.session.get(CART_SESSION_KEY)
        if not isinstance(data, list):
            data = []
        self.data = [
            line
            for line in data
            if isinstance(line, dict) and str(line.get("product_id", "")).isdigit()
        ]

    # -- persistence -----------------------------------------------------
    def _save(self):
        self.session[CART_SESSION_KEY] = self.data
        self.session.modified = True

    def clear(self):
        self.data = []
        self._save()

    # -- accessors -------------------------------------------------------
    def __len__(self):
        return sum(int(line.get("quantity", 0)) for line in self.data)

    def __bool__(self):
        return bool(self.data)

    def _products(self):
        ids = {int(line["product_id"]) for line in self.data}
        return {
            product.pk: product
            for product in Product.objects.filter(pk__in=ids, is_active=True)
            .select_related("category")
            .prefetch_related("images")
        }

    def items(self):
        products = self._products()
        items = []
        for index, line in enumerate(self.data):
            product = products.get(int(line["product_id"]))
            if not product:
                continue
            quantity = min(int(line.get("quantity", 0)), product.stock)
            if quantity < 1:
                continue
            items.append(
                {
                    "index": index,
                    "product": product,
                    "quantity": quantity,
                    "size": line.get("size", ""),
                    "color": line.get("color", ""),
                    "line_total": (product.effective_price * quantity).quantize(
                        Decimal("0.01")
                    ),
                }
            )
        return items

    @property
    def count(self):
        return sum(item["quantity"] for item in self.items())

    @property
    def subtotal(self):
        return sum(
            (item["line_total"] for item in self.items()), Decimal("0.00")
        ).quantize(Decimal("0.01"))

    @property
    def shipping_fee(self):
        if not self.items() or self.subtotal >= FREE_SHIPPING_THRESHOLD:
            return Decimal("0.00")
        return STANDARD_SHIPPING_FEE

    @property
    def total(self):
        return (self.subtotal + self.shipping_fee).quantize(Decimal("0.01"))

    @property
    def free_shipping_remaining(self):
        return max(
            FREE_SHIPPING_THRESHOLD - self.subtotal, Decimal("0.00")
        )

    @property
    def shipping_threshold(self):
        return FREE_SHIPPING_THRESHOLD

    # -- mutations -------------------------------------------------------
    def add(self, product, quantity=1, size="", color=""):
        """Add a product/option combination without exceeding stock."""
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
        if size and size not in product.size_list:
            return False, "Choose an available size."
        if color and color not in product.color_list:
            return False, "Choose an available colour."

        for line in self.data:
            if (
                int(line["product_id"]) == product.pk
                and line.get("size", "") == size
                and line.get("color", "") == color
            ):
                current = int(line.get("quantity", 0))
                break
        else:
            line = {
                "product_id": product.pk,
                "quantity": 0,
                "size": size,
                "color": color,
            }
            self.data.append(line)
            current = 0

        allowed = min(current + quantity, product.stock, MAX_QUANTITY_PER_LINE)
        if allowed == current:
            return False, "You already have all available stock in your cart."
        line["quantity"] = allowed
        self._save()
        return True, f"{product.name} was added to your shopping bag."

    def set_quantity(self, index, quantity):
        try:
            index = int(index)
            quantity = int(quantity)
        except (TypeError, ValueError):
            return False, "Enter a valid quantity."
        if not 0 <= index < len(self.data):
            return False, "That item is no longer in your bag."
        if quantity < 0:
            return False, "Enter a valid quantity."
        if quantity == 0:
            product = Product.objects.filter(
                pk=self.data[index]["product_id"]
            ).first()
            self.remove(index)
            return True, (
                f"{product.name} was removed from your bag."
                if product
                else "Item removed from your bag."
            )

        product = Product.objects.filter(pk=self.data[index]["product_id"]).first()
        if not product or not product.is_active:
            self.remove(index)
            return False, "This product is no longer available and was removed."
        quantity = min(quantity, product.stock, MAX_QUANTITY_PER_LINE)
        if quantity < 1:
            self.remove(index)
            return False, "This product is out of stock and was removed."
        self.data[index]["quantity"] = quantity
        self._save()
        return True, "Your shopping bag was updated."

    def remove(self, index):
        try:
            index = int(index)
        except (TypeError, ValueError):
            return
        if 0 <= index < len(self.data):
            self.data.pop(index)
            self._save()


def create_order_from_cart(cart, data, user=None):
    """Create an order using server-side prices and stock."""
    items = cart.items()
    subtotal = cart.subtotal
    shipping = cart.shipping_fee
    order = Order.objects.create(
        user=user,
        full_name=data["full_name"],
        email=data["email"],
        phone=data["phone"],
        address=data["address"],
        city=data.get("city", ""),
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
            size=item["size"],
            color=item["color"],
            unit_price=product.effective_price,
            quantity=item["quantity"],
        )
    return order
