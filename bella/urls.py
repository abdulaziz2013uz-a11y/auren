from django.urls import path

from . import views

app_name = "bella"

urlpatterns = [
    path("", views.home, name="home"),
    path("menu/", views.menu, name="menu"),
    path("menu/<slug:slug>/", views.item_detail, name="item_detail"),
    path("cart/", views.cart_detail, name="cart"),
    path("cart/add/", views.cart_add, name="cart_add"),
    path("cart/update/", views.cart_update, name="cart_update"),
    path("cart/remove/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/<str:number>/", views.order_detail, name="order_detail"),
    path("orders/<str:number>/cancel/", views.order_cancel, name="order_cancel"),
    path("reservations/", views.reserve, name="reserve"),
    path(
        "reservations/<str:reference>/",
        views.reservation_detail,
        name="reservation_detail",
    ),
    path("contact/", views.contact, name="contact"),
    path("account/", views.my_orders, name="account"),
    path("login/", views.BellaLoginView.as_view(), name="login"),
    path("logout/", views.BellaLogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/orders/", views.dashboard_orders, name="dashboard_orders"),
    path(
        "dashboard/orders/<str:number>/",
        views.dashboard_order_detail,
        name="dashboard_order_detail",
    ),
    path(
        "dashboard/orders/<str:number>/status/",
        views.dashboard_order_status,
        name="dashboard_order_status",
    ),
    path(
        "dashboard/reservations/",
        views.dashboard_reservations,
        name="dashboard_reservations",
    ),
    path(
        "dashboard/reservations/<str:reference>/status/",
        views.dashboard_reservation_status,
        name="dashboard_reservation_status",
    ),
    path("dashboard/menu/", views.dashboard_menu, name="dashboard_menu"),
    path(
        "dashboard/menu/new/", views.dashboard_item_form, name="dashboard_item_new"
    ),
    path(
        "dashboard/menu/<int:pk>/edit/",
        views.dashboard_item_form,
        name="dashboard_item_edit",
    ),
    path(
        "dashboard/menu/<int:pk>/delete/",
        views.dashboard_item_delete,
        name="dashboard_item_delete",
    ),
    path(
        "dashboard/categories/new/",
        views.dashboard_category_form,
        name="dashboard_category_new",
    ),
    path(
        "dashboard/categories/<int:pk>/edit/",
        views.dashboard_category_form,
        name="dashboard_category_edit",
    ),
]
