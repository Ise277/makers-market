"""Authenticated REST endpoints for stores, products, and reviews."""

from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import BasicAuthentication, SessionAuthentication
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from .models import Product, Review, Store
from .serializers import ProductSerializer, ReviewSerializer, StoreSerializer

API_AUTHENTICATION = (BasicAuthentication, SessionAuthentication)


class StoreCollectionPermission(BasePermission):
    message = "Your account does not have permission for this store operation."

    def has_permission(self, request, view):
        permissions = {
            "GET": "marketplace.view_store",
            "POST": "marketplace.add_store",
        }
        permission = permissions.get(request.method)
        if permission is None:
            return True  # Let DRF return 405 for unsupported methods.
        return request.user.has_perm(permission)


class StoreProductPermission(BasePermission):
    message = "Your account does not have permission for this product operation."

    def has_permission(self, request, view):
        permissions = {
            "GET": "marketplace.view_product",
            "POST": "marketplace.add_product",
        }
        permission = permissions.get(request.method)
        if permission is None:
            return True  # Let DRF return 405 for unsupported methods.
        return request.user.has_perm(permission)


class ReviewPermission(BasePermission):
    message = "Your account does not have permission to retrieve reviews."

    def has_permission(self, request, view):
        return request.user.has_perm("marketplace.view_review")


@api_view(["GET", "POST"])
@authentication_classes(API_AUTHENTICATION)
@permission_classes([IsAuthenticated, StoreCollectionPermission])
def store_collection(request):
    """List stores or let a vendor create a store owned by themselves."""
    if request.method == "POST":
        serializer = StoreSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    stores = Store.objects.select_related("owner").all()
    serializer = StoreSerializer(stores, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@authentication_classes(API_AUTHENTICATION)
@permission_classes([IsAuthenticated, StoreCollectionPermission])
def vendor_store_list(request, vendor_id):
    """List the stores belonging to one registered vendor."""
    vendor = get_object_or_404(User, pk=vendor_id, groups__name="Vendors")
    stores = Store.objects.filter(owner=vendor).select_related("owner")
    serializer = StoreSerializer(stores, many=True)
    return Response(serializer.data)


@api_view(["GET", "POST"])
@authentication_classes(API_AUTHENTICATION)
@permission_classes([IsAuthenticated, StoreProductPermission])
def store_product_collection(request, store_id):
    """List store products or add one to a store owned by the caller."""
    store = get_object_or_404(Store, pk=store_id)

    if request.method == "POST":
        if store.owner_id != request.user.pk:
            raise PermissionDenied("You can add products only to your own stores.")
        serializer = ProductSerializer(
            data=request.data,
            context={"request": request, "store": store},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(store=store)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    products = store.products.all()
    if store.owner_id != request.user.pk:
        products = products.filter(is_active=True)
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data)


@api_view(["GET"])
@authentication_classes(API_AUTHENTICATION)
@permission_classes([IsAuthenticated, ReviewPermission])
def product_review_list(request, product_id):
    """Return all buyer reviews associated with one product."""

    product = get_object_or_404(Product, pk=product_id)
    reviews = (
        Review.objects.filter(product=product)
        .select_related("author", "product")
        .all()
    )
    serializer = ReviewSerializer(reviews, many=True)
    return Response(serializer.data)
