def luxora_context(request):
    """Expose cart count and navigation categories to every LUXORA template."""
    from .cart import Cart
    from .models import Category

    return {
        "lux_cart_count": len(Cart(request)),
        "lux_categories": Category.objects.filter(is_active=True)[:6],
    }
