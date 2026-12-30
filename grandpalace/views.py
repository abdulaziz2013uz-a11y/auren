"""GRAND PALACE hotel views.

Bookings are allocated inside a transaction. The room must have no overlapping
active booking, which is re-checked on the server at write time.
"""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    AvailabilityForm,
    BookingForm,
    BookingStatusForm,
    ContactForm,
    RoomTypeForm,
)
from .models import Booking, Facility, Room, RoomType

BOOKING_SESSION_KEY = "palace_booking_refs"


def _safe_next(request, fallback):
    candidate = request.POST.get("next") or request.GET.get("next")
    if candidate and url_has_allowed_host_and_scheme(
        candidate, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return candidate
    return fallback


def _remember(request, reference):
    refs = request.session.get(BOOKING_SESSION_KEY, [])
    if not isinstance(refs, list):
        refs = []
    if reference not in refs:
        refs.append(reference)
    request.session[BOOKING_SESSION_KEY] = refs[-20:]


def _can_view(request, booking):
    if request.user.is_staff:
        return True
    refs = request.session.get(BOOKING_SESSION_KEY, [])
    return isinstance(refs, list) and booking.reference in refs


def _staff_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(
                f"{reverse('grandpalace:login')}?next={request.get_full_path()}"
            )
        if not (request.user.is_staff or request.user.is_superuser):
            raise Http404("Dashboard not found.")
        return view(request, *args, **kwargs)

    return wrapper


def _rooms():
    return RoomType.objects.filter(is_active=True).prefetch_related("images")


def home(request):
    room_types = _rooms()[:4]
    availability = AvailabilityForm(request.GET or None)
    searched = False
    results = None
    if request.GET and availability.is_valid():
        searched = True
        check_in = availability.cleaned_data["check_in"]
        check_out = availability.cleaned_data["check_out"]
        guests = availability.cleaned_data["guests"]
        results = [
            {
                "room_type": room_type,
                "available": room_type.available_rooms(check_in, check_out).count(),
            }
            for room_type in _rooms()
            if room_type.max_guests >= guests
        ]
    return render(
        request,
        "grandpalace/home.html",
        {
            "room_types": room_types,
            "facilities": Facility.objects.filter(group=Facility.Group.HOTEL)[:6],
            "availability_form": availability,
            "searched": searched,
            "results": results,
        },
    )


def rooms(request):
    room_types = _rooms()
    guests = request.GET.get("guests", "")
    if guests.isdigit():
        room_types = room_types.filter(max_guests__gte=int(guests))
    return render(
        request,
        "grandpalace/rooms.html",
        {"room_types": room_types, "guests": guests},
    )


def room_detail(request, slug):
    room_type = get_object_or_404(_rooms(), slug=slug)
    return render(
        request,
        "grandpalace/room_detail.html",
        {
            "room_type": room_type,
            "gallery": room_type.images.all(),
            "other_rooms": _rooms().exclude(pk=room_type.pk)[:3],
        },
    )


def book(request):
    initial = {}
    if request.GET.get("room"):
        room_type = RoomType.objects.filter(
            slug=request.GET["room"], is_active=True
        ).first()
        if room_type:
            initial["room_type"] = room_type
    for field in ("check_in", "check_out", "adults", "children"):
        if request.GET.get(field):
            initial[field] = request.GET[field]

    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                room_type = form.cleaned_data["room_type"]
                check_in = form.cleaned_data["check_in"]
                check_out = form.cleaned_data["check_out"]
                candidates = (
                    Room.objects.select_for_update()
                    .filter(room_type=room_type, is_active=True)
                    .order_by("number")
                )
                allocated = None
                for candidate in candidates:
                    if not Booking.overlapping(
                        check_in, check_out, room=candidate
                    ).exists():
                        allocated = candidate
                        break
                if allocated is None:
                    form.add_error(
                        "room_type",
                        "Those dates were just taken for this room type. "
                        "Please choose different dates.",
                    )
                else:
                    booking = form.save(commit=False)
                    booking.room = allocated
                    booking.nightly_rate = room_type.price_per_night
                    booking.total_price = room_type.price_per_night * (
                        check_out - check_in
                    ).days
                    booking.save()
                    _remember(request, booking.reference)
                    return redirect(
                        f"{booking.get_absolute_url()}?placed=1"
                    )
    else:
        form = BookingForm(initial=initial)

    return render(
        request,
        "grandpalace/book.html",
        {
            "form": form,
            "room_types": _rooms(),
            "preselected": initial.get("room_type"),
        },
    )


def booking_detail(request, reference):
    booking = get_object_or_404(Booking.objects.select_related("room", "room_type"), reference=reference)
    if not _can_view(request, booking):
        raise Http404("Booking not found.")
    return render(
        request,
        "grandpalace/booking_detail.html",
        {"booking": booking, "just_placed": request.GET.get("placed") == "1"},
    )


def booking_lookup(request):
    booking = None
    error = ""
    reference = request.GET.get("reference", "").strip()
    email = request.GET.get("email", "").strip()
    if reference and email:
        booking = Booking.objects.filter(
            reference__iexact=reference, email__iexact=email
        ).first()
        if booking:
            _remember(request, booking.reference)
            return redirect(booking.get_absolute_url())
        error = "No booking matches that reference and email address."
    return render(
        request,
        "grandpalace/lookup.html",
        {"reference": reference, "email": email, "error": error},
    )


@require_POST
def booking_cancel(request, reference):
    booking = get_object_or_404(Booking, reference=reference)
    if not _can_view(request, booking):
        raise Http404("Booking not found.")
    if not booking.is_cancellable:
        messages.error(request, "This booking can no longer be cancelled online.")
    else:
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
        messages.success(request, "Your booking was cancelled.")
    return redirect(booking.get_absolute_url())


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you. Our reservations team will reply shortly.")
            return redirect("grandpalace:contact")
    else:
        form = ContactForm()
    return render(
        request,
        "grandpalace/contact.html",
        {"form": form, "facilities": Facility.objects.all()},
    )


# ---------------------------------------------------------------------------
# Staff dashboard
# ---------------------------------------------------------------------------
class PalaceLoginView(LoginView):
    template_name = "grandpalace/auth/login.html"

    def get_success_url(self):
        return _safe_next(self.request, reverse_lazy("grandpalace:dashboard"))


class PalaceLogoutView(LogoutView):
    next_page = reverse_lazy("grandpalace:home")


@_staff_required
def dashboard(request):
    bookings = Booking.objects.select_related("room_type", "room")
    occupancy = bookings.filter(status=Booking.Status.CHECKED_IN).count()
    status_counts = {
        value: bookings.filter(status=value).count()
        for value, _ in Booking.Status.choices
    }
    top_count = max(status_counts.values(), default=0)
    status_chart = [
        {
            "label": label,
            "count": status_counts[value],
            "pct": round(status_counts[value] / top_count * 100) if top_count else 0,
        }
        for value, label in Booking.Status.choices
    ]
    return render(
        request,
        "grandpalace/dashboard/home.html",
        {
            "booking_count": bookings.count(),
            "pending_count": bookings.filter(status=Booking.Status.PENDING).count(),
            "arrivals": bookings.filter(status=Booking.Status.CONFIRMED)[:8],
            "revenue": bookings.exclude(
                status__in=[Booking.Status.CANCELLED, Booking.Status.NO_SHOW]
            ).aggregate(total=Sum("total_price"))["total"]
            or 0,
            "room_count": Room.objects.filter(is_active=True).count(),
            "occupancy": occupancy,
            "recent": bookings[:8],
            "status_counts": status_counts,
            "status_chart": status_chart,
        },
    )


@_staff_required
def dashboard_bookings(request):
    bookings = Booking.objects.select_related("room_type", "room")
    status = request.GET.get("status", "")
    query = request.GET.get("q", "").strip()
    if status in Booking.Status.values:
        bookings = bookings.filter(status=status)
    if query:
        from django.db.models import Q

        bookings = bookings.filter(
            Q(reference__icontains=query)
            | Q(full_name__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
        )
    page = Paginator(bookings, 15).get_page(request.GET.get("page"))
    return render(
        request,
        "grandpalace/dashboard/bookings.html",
        {
            "bookings": page.object_list,
            "page_obj": page,
            "status": status,
            "query": query,
            "statuses": Booking.Status.choices,
        },
    )


@_staff_required
def dashboard_booking_detail(request, reference):
    booking = get_object_or_404(
        Booking.objects.select_related("room", "room_type"), reference=reference
    )
    return render(
        request,
        "grandpalace/dashboard/booking_detail.html",
        {"booking": booking, "form": BookingStatusForm(instance=booking)},
    )


@_staff_required
@require_POST
def dashboard_booking_status(request, reference):
    booking = get_object_or_404(Booking, reference=reference)
    form = BookingStatusForm(request.POST, instance=booking)
    if form.is_valid():
        booking = form.save(commit=False)
        if booking.status in Booking.ACTIVE_STATUSES:
            clash = Booking.overlapping(
                booking.check_in, booking.check_out, room=booking.room
            ).exclude(pk=booking.pk)
            if clash.exists():
                messages.error(
                    request,
                    "That room already has an active booking for these dates.",
                )
                return redirect("grandpalace:dashboard_booking_detail", reference=reference)
        booking.save()
        messages.success(request, f"Booking {booking.reference} updated.")
    else:
        messages.error(request, "Choose a valid status.")
    return redirect("grandpalace:dashboard_booking_detail", reference=reference)


@_staff_required
def dashboard_rooms(request):
    room_types = _rooms().annotate(booking_total=Count("bookings"))
    return render(
        request,
        "grandpalace/dashboard/rooms.html",
        {"room_types": room_types, "rooms": Room.objects.select_related("room_type")},
    )


@_staff_required
def dashboard_room_form(request, pk=None):
    room_type = get_object_or_404(RoomType, pk=pk) if pk else None
    if request.method == "POST":
        form = RoomTypeForm(request.POST, instance=room_type)
        if form.is_valid():
            form.save()
            messages.success(request, "Room type saved.")
            return redirect("grandpalace:dashboard_rooms")
    else:
        form = RoomTypeForm(instance=room_type)
    return render(
        request,
        "grandpalace/dashboard/room_form.html",
        {"form": form, "room_type": room_type},
    )
