from django.urls import path

from . import views

app_name = "store"

urlpatterns = [
    path("", views.home, name="home"),
    path("products/", views.product_list, name="product_list"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart_detail, name="cart"),
    path("cart/add/", views.cart_add, name="cart_add"),
    path("cart/update/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<str:number>/", views.order_detail, name="order_detail"),
    path("order/<str:number>/cancel/", views.order_cancel, name="order_cancel"),
    path("register/", views.register, name="register"),
    path("login/", views.StoreLoginView.as_view(), name="login"),
    path("logout/", views.StoreLogoutView.as_view(), name="logout"),
    path("account/", views.account, name="account"),
    path("account/orders/", views.order_history, name="order_history"),
    # Staff dashboard
    path("dashboard/", views.dashboard_home, name="dashboard"),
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
        "dashboard/products/",
        views.dashboard_products,
        name="dashboard_products",
    ),
    path(
        "dashboard/products/new/",
        views.dashboard_product_form,
        name="dashboard_product_new",
    ),
    path(
        "dashboard/products/<int:pk>/edit/",
        views.dashboard_product_form,
        name="dashboard_product_edit",
    ),
    path(
        "dashboard/products/<int:pk>/delete/",
        views.dashboard_product_delete,
        name="dashboard_product_delete",
    ),
    path(
        "dashboard/products/<int:pk>/images/",
        views.dashboard_product_images,
        name="dashboard_product_images",
    ),
    path(
        "dashboard/categories/",
        views.dashboard_categories,
        name="dashboard_categories",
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
    path(
        "dashboard/categories/<int:pk>/delete/",
        views.dashboard_category_delete,
        name="dashboard_category_delete",
    ),
    path(
        "dashboard/customers/",
        views.dashboard_customers,
        name="dashboard_customers",
    ),
]
