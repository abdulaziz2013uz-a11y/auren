from django.contrib import admin

from .models import Booking, ContactMessage, Facility, Room, RoomImage, RoomType


class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 1


class RoomInline(admin.TabularInline):
    model = Room
    extra = 1


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ["name", "group", "display_order"]
    list_filter = ["group"]


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ["name", "price_per_night", "max_guests", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["name", "tagline"]
    prepopulated_fields = {"slug": ["name"]}
    inlines = [RoomImageInline, RoomInline]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        "reference",
        "full_name",
        "room_type",
        "room",
        "check_in",
        "check_out",
        "status",
        "total_price",
    ]
    list_filter = ["status", "room_type", "check_in"]
    search_fields = ["reference", "full_name", "email", "phone"]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "created_at", "is_read"]
    list_filter = ["is_read"]
