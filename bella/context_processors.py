from .cart import Cart
from .models import Category


def bella_context(request):
    try:
        count = len(Cart(request))
    except Exception:  # pragma: no cover - session unavailable during setup
        count = 0
    return {
        "bella_cart_count": count,
        "bella_categories": Category.objects.filter(is_active=True),
    }
