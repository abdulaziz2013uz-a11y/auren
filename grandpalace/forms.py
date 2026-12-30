"""GRAND PALACE forms — date ranges and capacity are validated server-side."""

from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Booking, ContactMessage, RoomType

MAX_NIGHTS = 30
BOOKING_WINDOW_DAYS = 365


class AvailabilityForm(forms.Form):
    """Small form used on the homepage and room list to check dates."""

    check_in = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}), label="Check-in"
    )
    check_out = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}), label="Check-out"
    )
    guests = forms.IntegerField(min_value=1, max_value=8, initial=2, label="Guests")

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get("check_in")
        check_out = cleaned.get("check_out")
        if check_in and check_out:
            if check_in < timezone.localdate():
                self.add_error("check_in", "Check-in cannot be in the past.")
            if check_out <= check_in:
                self.add_error("check_out", "Check-out must be after check-in.")
            elif (check_out - check_in).days > MAX_NIGHTS:
                self.add_error(
                    "check_out", f"Stays are limited to {MAX_NIGHTS} nights online."
                )
        return cleaned


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = [
            "room_type",
            "check_in",
            "check_out",
            "adults",
            "children",
            "full_name",
            "email",
            "phone",
            "country",
            "special_requests",
        ]
        widgets = {
            "check_in": forms.DateInput(attrs={"type": "date"}),
            "check_out": forms.DateInput(attrs={"type": "date"}),
            "special_requests": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["room_type"].queryset = RoomType.objects.filter(is_active=True)
        today = timezone.localdate()
        self.fields["check_in"].widget.attrs.update({"min": today.isoformat()})
        self.fields["check_out"].widget.attrs.update(
            {"min": (today + timedelta(days=1)).isoformat()}
        )

    def clean_check_in(self):
        value = self.cleaned_data["check_in"]
        today = timezone.localdate()
        if value < today:
            raise forms.ValidationError("Check-in cannot be in the past.")
        if value > today + timedelta(days=BOOKING_WINDOW_DAYS):
            raise forms.ValidationError("We accept bookings up to one year ahead.")
        return value

    def clean(self):
        cleaned = super().clean()
        check_in = cleaned.get("check_in")
        check_out = cleaned.get("check_out")
        room_type = cleaned.get("room_type")
        adults = cleaned.get("adults") or 0
        children = cleaned.get("children") or 0

        if check_in and check_out:
            if check_out <= check_in:
                self.add_error("check_out", "Check-out must be after check-in.")
            elif (check_out - check_in).days > MAX_NIGHTS:
                self.add_error(
                    "check_out", f"Stays are limited to {MAX_NIGHTS} nights online."
                )
            elif (check_out - check_in).days < 1:
                self.add_error("check_out", "A minimum stay of one night applies.")

        if room_type:
            if adults < 1:
                self.add_error("adults", "At least one adult is required.")
            if adults + children > room_type.max_guests:
                self.add_error(
                    "adults",
                    f"{room_type.name} sleeps up to {room_type.max_guests} guests.",
                )
            if (
                check_in
                and check_out
                and check_out > check_in
                and not room_type.is_available(check_in, check_out)
            ):
                self.add_error(
                    "room_type",
                    "That room type is fully booked for these dates. "
                    "Please choose other dates or another room.",
                )
        return cleaned


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}


class BookingStatusForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["status"]


class RoomTypeForm(forms.ModelForm):
    class Meta:
        model = RoomType
        fields = [
            "name",
            "tagline",
            "description",
            "price_per_night",
            "size_sqm",
            "max_guests",
            "bed_type",
            "view",
            "facilities",
            "is_active",
            "display_order",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "facilities": forms.CheckboxSelectMultiple(),
        }
