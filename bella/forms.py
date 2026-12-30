"""BELLA forms — all validation is repeated on the server."""

from datetime import datetime, time, timedelta

from django import forms
from django.utils import timezone

from .models import Category, ContactMessage, MenuItem, Order, Reservation

OPENING_TIME = time(12, 0)
LAST_SEATING = time(22, 0)
BOOKING_WINDOW_DAYS = 120
MAX_GUESTS = 20


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=120, label="Full name")
    email = forms.EmailField(label="Email address")
    phone = forms.CharField(max_length=30, label="Phone number")
    service = forms.ChoiceField(
        choices=Order.Service.choices,
        initial=Order.Service.DELIVERY,
        label="Service",
    )
    address = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Delivery address",
    )
    requested_for = forms.TimeField(
        required=False,
        label="Preferred time",
        widget=forms.TimeInput(attrs={"type": "time"}),
    )
    notes = forms.CharField(
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Notes for the kitchen",
    )

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("service") == Order.Service.DELIVERY and not cleaned.get(
            "address", ""
        ).strip():
            self.add_error("address", "A delivery address is required.")
        requested_for = cleaned.get("requested_for")
        if requested_for and not (OPENING_TIME <= requested_for <= LAST_SEATING):
            self.add_error(
                "requested_for",
                "BELLA serves between 12:00 and 22:00. Choose a time in that window.",
            )
        return cleaned


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = [
            "full_name",
            "email",
            "phone",
            "date",
            "time",
            "guests",
            "occasion",
            "notes",
        ]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_date(self):
        value = self.cleaned_data["date"]
        today = timezone.localdate()
        if value < today:
            raise forms.ValidationError("Choose a date from today onwards.")
        if value > today + timedelta(days=BOOKING_WINDOW_DAYS):
            raise forms.ValidationError(
                f"We accept reservations up to {BOOKING_WINDOW_DAYS} days ahead."
            )
        return value

    def clean_time(self):
        value = self.cleaned_data["time"]
        if not (OPENING_TIME <= value <= LAST_SEATING):
            raise forms.ValidationError(
                "We seat guests between 12:00 and 22:00. Choose a time in that window."
            )
        return value

    def clean_guests(self):
        value = self.cleaned_data["guests"]
        if value < 1:
            raise forms.ValidationError("At least one guest is required.")
        if value > MAX_GUESTS:
            raise forms.ValidationError(
                f"For parties larger than {MAX_GUESTS}, please call the restaurant."
            )
        return value

    def clean(self):
        cleaned = super().clean()
        date = cleaned.get("date")
        slot = cleaned.get("time")
        full_name = cleaned.get("full_name")
        if date and slot and full_name:
            requested = timezone.make_aware(datetime.combine(date, slot))
            if requested < timezone.localtime():
                self.add_error("time", "That time has already passed. Choose a later slot.")
            clash = Reservation.objects.filter(
                date=date,
                time=slot,
                full_name__iexact=full_name,
            ).exclude(status=Reservation.Status.CANCELLED)
            if self.instance.pk:
                clash = clash.exclude(pk=self.instance.pk)
            if clash.exists():
                self.add_error(
                    "time",
                    "A reservation under this name already exists for that slot.",
                )
        return cleaned


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}


class DashboardMenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = [
            "category",
            "name",
            "short_description",
            "description",
            "price",
            "image",
            "allergens",
            "is_vegetarian",
            "is_spicy",
            "is_featured",
            "is_available",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}


class DashboardCategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "description", "image", "display_order", "is_active"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status"]


class ReservationStatusForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ["status"]
