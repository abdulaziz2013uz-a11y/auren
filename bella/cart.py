"""Session cart for BELLA. Prices always come from the database."""

from decimal import Decimal

from .models import MenuItem, Order

CART_SESSION_KEY = "bella_cart"
MAX_QUANTITY = 20
DELIVERY_FEE = Decimal("4.00")
FREE_DELIVERY_THRESHOLD = Decimal("60.00")


class Cart:
    def __init__(self, request):
        self.session = request.session
        data = self.session.get(CART_SESSION_KEY)
        self.data = data if isinstance(data, dict) else {}
        self.data = {
            str(key): int(value)
            for key, value in self.data.items()
            if str(key).isdigit() and int(value) > 0
        }

    def _save(self):
        self.session[CART_SESSION_KEY] = self.data
        self.session.modified = True

    def __len__(self):
        return sum(self.data.values())

    def __bool__(self):
        return bool(self.data)

    def items(self):
        products = MenuItem.objects.filter(
            pk__in=[int(key) for key in self.data], is_available=True
        ).select_related("category")
        items = []
        for item in products:
            quantity = min(self.data.get(str(item.pk), 0), MAX_QUANTITY)
            if quantity < 1:
                continue
            items.append(
                {
                    "item": item,
                    "quantity": quantity,
                    "line_total": (item.price * quantity).quantize(Decimal("0.01")),
                }
            )
        return items

    @property
    def subtotal(self):
        return sum((line["line_total"] for line in self.items()), Decimal("0.00"))

    @property
    def delivery_fee(self):
        if not self.items() or self.subtotal >= FREE_DELIVERY_THRESHOLD:
            return Decimal("0.00")
        return DELIVERY_FEE

    @property
    def total(self):
        return (self.subtotal + self.delivery_fee).quantize(Decimal("0.01"))

    @property
    def free_delivery_remaining(self):
        return max(FREE_DELIVERY_THRESHOLD - self.subtotal, Decimal("0.00"))

    def add(self, item, quantity=1):
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            quantity = 0
        if quantity < 1:
            return False, "Choose a quantity of at least 1."
        if not item.is_available:
            return False, "This dish is currently unavailable."
        key = str(item.pk)
        current = self.data.get(key, 0)
        allowed = min(current + quantity, MAX_QUANTITY)
        if allowed == current:
            return False, "You have reached the maximum quantity for this dish."
        self.data[key] = allowed
        self._save()
        return True, f"{item.name} was added to your order."

    def set_quantity(self, item_id, quantity):
        try:
            item_id = str(int(item_id))
            quantity = int(quantity)
        except (TypeError, ValueError):
            return False
        if quantity <= 0:
            self.data.pop(item_id, None)
        else:
            self.data[item_id] = min(quantity, MAX_QUANTITY)
        self._save()
        return True

    def remove(self, item_id):
        self.data.pop(str(item_id), None)
        self._save()

    def clear(self):
        self.data = {}
        self._save()


def create_order_from_cart(cart, data):
    items = cart.items()
    subtotal = cart.subtotal
    delivery = cart.delivery_fee if data["service"] == Order.Service.DELIVERY else Decimal("0.00")
    order = Order.objects.create(
        full_name=data["full_name"],
        email=data["email"],
        phone=data["phone"],
        service=data["service"],
        address=data.get("address", ""),
        requested_for=data.get("requested_for"),
        notes=data.get("notes", ""),
        subtotal=subtotal,
        delivery_fee=delivery,
        total=(subtotal + delivery).quantize(Decimal("0.01")),
    )
    for line in items:
        order.items.create(
            menu_item=line["item"],
            item_name=line["item"].name,
            unit_price=line["item"].price,
            quantity=line["quantity"],
        )
    return order
