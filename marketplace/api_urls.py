"""REST API URLconf, mounted at /api/ by the project."""

from django.urls import path

from . import api_views

app_name = "api"

urlpatterns = [
    path("stores/", api_views.store_collection, name="store_collection"),
    path(
        "vendors/<int:vendor_id>/stores/",
        api_views.vendor_store_list,
        name="vendor_store_list",
    ),
    path(
        "stores/<int:store_id>/products/",
        api_views.store_product_collection,
        name="store_product_collection",
    ),
    path(
        "products/<int:product_id>/reviews/",
        api_views.product_review_list,
        name="product_review_list",
    ),
]
