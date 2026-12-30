from django.contrib import admin

from .models import Category, ContactMessage, MenuItem, Order, OrderItem, Reservation


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ["line_total"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "display_order", "is_active"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "is_available", "is_featured"]
    list_filter = ["category", "is_available", "is_featured", "is_vegetarian"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["number", "full_name", "service", "status", "total", "created_at"]
    list_filter = ["status", "service"]
    search_fields = ["number", "full_name", "phone", "email"]
    inlines = [OrderItemInline]


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ["reference", "full_name", "date", "time", "guests", "status"]
    list_filter = ["status", "date"]
    search_fields = ["reference", "full_name", "phone", "email"]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "created_at", "is_read"]
    list_filter = ["is_read"]
