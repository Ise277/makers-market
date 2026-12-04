"""Useful administration without exposing password-reset token hashes."""

from django.contrib import admin

from .models import Order, OrderItem, Product, ResetToken, Review, Store


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__username")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "store", "price", "stock", "is_active")
    list_filter = ("is_active", "store")
    search_fields = ("name", "store__name")
    readonly_fields = ("created_at", "updated_at")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        "product",
        "product_name",
        "store_name",
        "quantity",
        "unit_price",
    )
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "buyer", "email", "total", "created_at")
    search_fields = ("order_number", "buyer__username", "email")
    readonly_fields = ("order_number", "buyer", "email", "total", "created_at")
    inlines = (OrderItemInline,)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "author", "rating", "verified", "created_at")
    list_filter = ("verified", "rating")
    search_fields = ("product__name", "author__username")


@admin.register(ResetToken)
class ResetTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "expires_at", "used", "created_at")
    readonly_fields = ("user", "token_hash", "expires_at", "used", "created_at")
    exclude = ("token_hash",)

    def has_add_permission(self, request):
        return False
