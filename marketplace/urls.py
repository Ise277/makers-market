"""Named routes for the complete marketplace workflow."""

from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "marketplace"

urlpatterns = [
    path("", views.home, name="home"),
    path("reddit/", views.reddit_feed, name="reddit_feed"),
    path("register/", views.register, name="register"),
    path("login/", views.MarketLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password-reset/", views.password_reset_request, name="password_reset"),
    path(
        "reset/<str:token>/",
        views.password_reset_confirm,
        name="password_reset_confirm",
    ),
    path("stores/<int:pk>/", views.store_detail, name="store_detail"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("shop/", views.vendor_dashboard, name="vendor_dashboard"),
    path("shop/stores/new/", views.store_create, name="store_create"),
    path("shop/stores/<int:pk>/edit/", views.store_update, name="store_update"),
    path(
        "shop/stores/<int:pk>/delete/",
        views.store_delete,
        name="store_delete",
    ),
    path(
        "shop/stores/<int:store_pk>/products/new/",
        views.product_create,
        name="product_create",
    ),
    path(
        "shop/products/<int:pk>/edit/",
        views.product_update,
        name="product_update",
    ),
    path(
        "shop/products/<int:pk>/delete/",
        views.product_delete,
        name="product_delete",
    ),
    path("products/<int:pk>/cart/add/", views.cart_add, name="cart_add"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/<int:pk>/update/", views.cart_update, name="cart_update"),
    path("cart/<int:pk>/remove/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/", views.order_list, name="order_list"),
    path("orders/<str:order_number>/", views.order_detail, name="order_detail"),
    path("products/<int:pk>/review/", views.review_create, name="review_create"),
    path("reviews/<int:pk>/edit/", views.review_update, name="review_update"),
    path(
        "reviews/<int:pk>/delete/",
        views.review_delete,
        name="review_delete",
    ),
]
