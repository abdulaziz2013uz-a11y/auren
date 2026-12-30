from django.urls import path

from . import views

app_name = "grandpalace"

urlpatterns = [
    path("", views.home, name="home"),
    path("rooms/", views.rooms, name="rooms"),
    path("rooms/<slug:slug>/", views.room_detail, name="room_detail"),
    path("book/", views.book, name="book"),
    path("bookings/lookup/", views.booking_lookup, name="booking_lookup"),
    path("bookings/<str:reference>/", views.booking_detail, name="booking_detail"),
    path(
        "bookings/<str:reference>/cancel/",
        views.booking_cancel,
        name="booking_cancel",
    ),
    path("contact/", views.contact, name="contact"),
    path("login/", views.PalaceLoginView.as_view(), name="login"),
    path("logout/", views.PalaceLogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path(
        "dashboard/bookings/",
        views.dashboard_bookings,
        name="dashboard_bookings",
    ),
    path(
        "dashboard/bookings/<str:reference>/",
        views.dashboard_booking_detail,
        name="dashboard_booking_detail",
    ),
    path(
        "dashboard/bookings/<str:reference>/status/",
        views.dashboard_booking_status,
        name="dashboard_booking_status",
    ),
    path("dashboard/rooms/", views.dashboard_rooms, name="dashboard_rooms"),
    path(
        "dashboard/rooms/new/",
        views.dashboard_room_form,
        name="dashboard_room_new",
    ),
    path(
        "dashboard/rooms/<int:pk>/edit/",
        views.dashboard_room_form,
        name="dashboard_room_edit",
    ),
]
