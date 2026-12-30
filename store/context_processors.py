def cart_summary(request):
    """Expose the cart item count and navigation collections to templates."""

    from .cart import Cart
    from .models import Category

    return {
        "store_cart_count": len(Cart(request)),
        "nav_categories": Category.objects.filter(is_active=True)[:8],
    }
