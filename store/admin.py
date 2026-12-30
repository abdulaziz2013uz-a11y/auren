from django.contrib import admin
from django.db.models import Sum

from .models import (
    Category,
    CustomerProfile,
    Order,
    OrderItem,
    Product,
    ProductImage,
)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "display_order", "is_active", "product_count")
    list_editable = ("display_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

    @admin.display(description="Products")
    def product_count(self, obj):
        return obj.products.count()


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name", "category", "sku", "price", "compare_at_price",
        "stock", "is_active", "is_featured",
    )
    list_filter = ("category", "is_active", "is_featured")
    list_editable = ("price", "stock", "is_active", "is_featured")
    search_fields = ("name", "sku", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInline]
    fieldsets = (
        ("Identity", {"fields": ("name", "slug", "category", "sku")}),
        ("Storefront copy", {"fields": ("short_description", "description")}),
        ("Pricing & stock", {"fields": ("price", "compare_at_price", "stock")}),
        ("Presentation", {"fields": ("cover_image", "is_active", "is_featured")}),
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = (
        "product", "product_name", "sku", "unit_price", "quantity", "line_total",
    )
    fields = readonly_fields

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "full_name", "status", "total", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("number", "full_name", "email", "phone")
    inlines = [OrderItemInline]
    readonly_fields = (
        "number", "user", "subtotal", "shipping_fee", "total",
        "created_at", "updated_at",
    )
    list_editable = ("status",)

    def has_add_permission(self, request):
        return False


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "alt_text", "display_order")
    search_fields = ("product__name", "alt_text")


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "city")
    search_fields = ("user__username", "user__email", "phone")
    readonly_fields = ("created_at",)
