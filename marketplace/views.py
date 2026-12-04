"""Request handlers for the marketplace's public, buyer, and vendor flows."""

import hashlib
import logging
import secrets
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.models import Group, User
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .cart import Cart
from .decorators import buyer_required, role_permission_required, vendor_required
from .emails import send_invoice_email, send_password_reset_email
from .functions.reddit import RedditFeedError, get_reddit_posts
from .forms import (
    CartQuantityForm,
    ForgotPasswordForm,
    ProductForm,
    RegistrationForm,
    ReviewForm,
    StoreForm,
)
from .models import Order, OrderItem, Product, ResetToken, Review, Store

logger = logging.getLogger(__name__)


class MarketLoginView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True

    def form_valid(self, form):
        self.request.session.set_expiry(3600)
        return super().form_valid(form)

    def get_success_url(self):
        requested_url = self.get_redirect_url()
        if requested_url:
            return requested_url
        if self.request.user.groups.filter(name="Vendors").exists():
            return reverse("marketplace:vendor_dashboard")
        return super().get_success_url()


@require_http_methods(["GET"])
def home(request):
    query = request.GET.get("q", "").strip()
    store_id = request.GET.get("store", "")
    products = Product.objects.filter(is_active=True).select_related("store")
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(store__name__icontains=query)
        )
    if store_id.isdigit():
        products = products.filter(store_id=store_id)
    stores = Store.objects.filter(products__is_active=True).distinct()
    return render(
        request,
        "marketplace/product_list.html",
        {
            "products": products,
            "stores": stores,
            "query": query,
            "selected_store": store_id,
        },
    )


@require_http_methods(["GET"])
def store_detail(request, pk):
    store = get_object_or_404(Store, pk=pk)
    can_manage = (
        request.user.is_authenticated
        and store.owner_id == request.user.pk
        and request.user.has_perm("marketplace.change_store")
    )
    products = store.products.all() if can_manage else store.products.filter(is_active=True)
    return render(
        request,
        "marketplace/store_detail.html",
        {"store": store, "products": products, "can_manage": can_manage},
    )


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("marketplace:home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save(commit=False)
            user.email = form.cleaned_data["email"]
            user.save()
            group_name = (
                "Vendors"
                if form.cleaned_data["account_type"] == "vendor"
                else "Buyers"
            )
            user.groups.add(Group.objects.get(name=group_name))
        login(request, user)
        request.session.set_expiry(3600)
        messages.success(request, f"Welcome to Makers Market, {user.username}.")
        if group_name == "Vendors":
            return redirect("marketplace:vendor_dashboard")
        return redirect("marketplace:home")
    return render(request, "marketplace/register.html", {"form": form})


@vendor_required
@require_http_methods(["GET"])
def vendor_dashboard(request):
    stores = request.user.stores.annotate(product_total=Count("products"))
    return render(request, "marketplace/vendor_dashboard.html", {"stores": stores})


@role_permission_required("Vendors", "marketplace.add_store")
@require_http_methods(["GET", "POST"])
def store_create(request):
    form = StoreForm(request.POST or None, owner=request.user)
    if request.method == "POST" and form.is_valid():
        store = form.save(commit=False)
        store.owner = request.user
        store.save()
        messages.success(request, "Store created. You can now add products.")
        return redirect(store)
    return render(
        request,
        "marketplace/form_page.html",
        {"form": form, "heading": "Open a store", "submit_label": "Create store"},
    )


@role_permission_required("Vendors", "marketplace.change_store")
@require_http_methods(["GET", "POST"])
def store_update(request, pk):
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    form = StoreForm(request.POST or None, instance=store, owner=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Store details updated.")
        return redirect(store)
    return render(
        request,
        "marketplace/form_page.html",
        {"form": form, "heading": "Edit store", "submit_label": "Save changes"},
    )


@role_permission_required("Vendors", "marketplace.delete_store")
@require_http_methods(["GET", "POST"])
def store_delete(request, pk):
    store = get_object_or_404(Store, pk=pk, owner=request.user)
    if request.method == "POST":
        store.delete()
        messages.success(request, "Store and its products were removed.")
        return redirect("marketplace:vendor_dashboard")
    return render(
        request,
        "marketplace/confirm_delete.html",
        {"target": store, "cancel_url": store.get_absolute_url()},
    )


@role_permission_required("Vendors", "marketplace.add_product")
@require_http_methods(["GET", "POST"])
def product_create(request, store_pk):
    store = get_object_or_404(Store, pk=store_pk, owner=request.user)
    form = ProductForm(request.POST or None, request.FILES or None, store=store)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.store = store
        product.save()
        messages.success(request, "Product added to your store.")
        return redirect(product)
    return render(
        request,
        "marketplace/form_page.html",
        {
            "form": form,
            "heading": f"Add a product to {store.name}",
            "submit_label": "Add product",
        },
    )


@role_permission_required("Vendors", "marketplace.change_product")
@require_http_methods(["GET", "POST"])
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    form = ProductForm(
        request.POST or None,
        request.FILES or None,
        instance=product,
        store=product.store,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Product updated.")
        return redirect(product)
    return render(
        request,
        "marketplace/form_page.html",
        {"form": form, "heading": "Edit product", "submit_label": "Save changes"},
    )


@role_permission_required("Vendors", "marketplace.delete_product")
@require_http_methods(["GET", "POST"])
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, store__owner=request.user)
    store = product.store
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product removed.")
        return redirect(store)
    return render(
        request,
        "marketplace/confirm_delete.html",
        {"target": product, "cancel_url": product.get_absolute_url()},
    )


@require_http_methods(["GET"])
def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related("store"),
        pk=pk,
    )
    owns_product = (
        request.user.is_authenticated
        and product.store.owner_id == request.user.pk
        and request.user.has_perm("marketplace.change_product")
    )
    if not product.is_active and not owns_product:
        return render(request, "404.html", status=404)
    reviews = product.reviews.select_related("author")
    buyer_review = None
    if request.user.is_authenticated:
        buyer_review = reviews.filter(author=request.user).first()
    return render(
        request,
        "marketplace/product_detail.html",
        {
            "product": product,
            "reviews": reviews,
            "owns_product": owns_product,
            "buyer_review": buyer_review,
        },
    )


@buyer_required
@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    form = CartQuantityForm(request.POST)
    if form.is_valid():
        try:
            Cart(request).add(product, form.cleaned_data["quantity"])
            messages.success(request, f"{product.name} added to your cart.")
        except ValueError as error:
            messages.error(request, str(error))
    else:
        messages.error(request, "Enter a valid quantity of at least one.")
    return redirect(product)


@buyer_required
@require_http_methods(["GET"])
def cart_detail(request):
    cart = Cart(request)
    return render(
        request,
        "marketplace/cart.html",
        {"cart_rows": cart.items(), "cart_total": cart.total},
    )


@buyer_required
@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    form = CartQuantityForm(request.POST)
    if form.is_valid():
        try:
            Cart(request).set_quantity(product, form.cleaned_data["quantity"])
            messages.success(request, "Cart updated.")
        except ValueError as error:
            messages.error(request, str(error))
    else:
        messages.error(request, "Enter a valid quantity of at least one.")
    return redirect("marketplace:cart_detail")


@buyer_required
@require_POST
def cart_remove(request, pk):
    Cart(request).remove(pk)
    messages.success(request, "Item removed from your cart.")
    return redirect("marketplace:cart_detail")


@role_permission_required("Buyers", "marketplace.add_order")
@require_http_methods(["GET", "POST"])
def checkout(request):
    cart = Cart(request)
    if request.method == "GET":
        return render(
            request,
            "marketplace/checkout.html",
            {"cart_rows": cart.items(), "cart_total": cart.total},
        )
    if not cart.cart:
        messages.error(request, "Your cart is empty.")
        return redirect("marketplace:home")
    try:
        with transaction.atomic():
            product_ids = [int(product_id) for product_id in cart.cart]
            products = Product.objects.select_for_update().filter(pk__in=product_ids)
            locked_products = {product.pk: product for product in products}
            checkout_rows = []
            for product_id, quantity in cart.cart.items():
                product = locked_products.get(int(product_id))
                if product is None or not product.is_active:
                    raise ValueError("A cart item is no longer available.")
                if quantity > product.stock:
                    raise ValueError(
                        f"Only {product.stock} unit(s) of {product.name} remain."
                    )
                checkout_rows.append((product, quantity))
            total = sum(
                (product.price * quantity for product, quantity in checkout_rows),
                0,
            )
            order_number = ""
            while not order_number or Order.objects.filter(
                order_number=order_number
            ).exists():
                order_number = (
                    f"MM-{timezone.now():%Y%m%d}-"
                    f"{secrets.token_hex(4).upper()}"
                )
            order = Order.objects.create(
                order_number=order_number,
                buyer=request.user,
                email=request.user.email,
                total=total,
            )
            for product, quantity in checkout_rows:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    store_name=product.store.name,
                    quantity=quantity,
                    unit_price=product.price,
                )
                product.stock -= quantity
                product.save(update_fields=("stock", "updated_at"))
    except ValueError as error:
        messages.error(request, str(error))
        return redirect("marketplace:cart_detail")

    cart.clear()
    try:
        send_invoice_email(order)
        messages.success(request, f"Order {order.order_number} placed; invoice sent.")
    except Exception:
        logger.exception("Invoice email failed for order %s", order.order_number)
        messages.warning(
            request,
            f"Order {order.order_number} was placed, but the invoice email "
            "could not be sent. Your order remains available below.",
        )
    return redirect(order)


@role_permission_required("Buyers", "marketplace.view_order")
@require_http_methods(["GET"])
def order_list(request):
    orders = request.user.orders.all()
    return render(request, "marketplace/order_list.html", {"orders": orders})


@role_permission_required("Buyers", "marketplace.view_order")
@require_http_methods(["GET"])
def order_detail(request, order_number):
    order = get_object_or_404(
        Order,
        order_number=order_number,
        buyer=request.user,
    )
    return render(request, "marketplace/order_detail.html", {"order": order})


def buyer_has_purchased(user, product):
    return OrderItem.objects.filter(
        order__buyer=user,
        product=product,
    ).exists()


@role_permission_required("Buyers", "marketplace.add_review")
@require_http_methods(["GET", "POST"])
def review_create(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if Review.objects.filter(product=product, author=request.user).exists():
            form.add_error(None, "You have already reviewed this product.")
        else:
            review = form.save(commit=False)
            review.product = product
            review.author = request.user
            review.verified = buyer_has_purchased(request.user, product)
            review.save()
            messages.success(
                request,
                "Verified purchase review posted."
                if review.verified
                else "Unverified review posted.",
            )
            return redirect(product)
    return render(
        request,
        "marketplace/form_page.html",
        {
            "form": form,
            "heading": f"Review {product.name}",
            "submit_label": "Post review",
        },
    )


@role_permission_required("Buyers", "marketplace.change_review")
@require_http_methods(["GET", "POST"])
def review_update(request, pk):
    review = get_object_or_404(Review, pk=pk, author=request.user)
    form = ReviewForm(request.POST or None, instance=review)
    if request.method == "POST" and form.is_valid():
        review = form.save(commit=False)
        review.verified = buyer_has_purchased(request.user, review.product)
        review.save()
        messages.success(request, "Review updated.")
        return redirect(review.product)
    return render(
        request,
        "marketplace/form_page.html",
        {"form": form, "heading": "Edit review", "submit_label": "Save changes"},
    )


@role_permission_required("Buyers", "marketplace.delete_review")
@require_http_methods(["GET", "POST"])
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk, author=request.user)
    product = review.product
    if request.method == "POST":
        review.delete()
        messages.success(request, "Review deleted.")
        return redirect(product)
    return render(
        request,
        "marketplace/confirm_delete.html",
        {"target": review, "cancel_url": product.get_absolute_url()},
    )


@require_http_methods(["GET", "POST"])
def password_reset_request(request):
    form = ForgotPasswordForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].lower()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            token = secrets.token_urlsafe(32)
            ResetToken.objects.filter(user=user, used=False).update(used=True)
            ResetToken.objects.create(
                user=user,
                token_hash=hashlib.sha256(token.encode()).hexdigest(),
                expires_at=timezone.now() + timedelta(minutes=30),
            )
            reset_url = request.build_absolute_uri(
                reverse("marketplace:password_reset_confirm", kwargs={"token": token})
            )
            try:
                send_password_reset_email(user, reset_url)
            except Exception:
                logger.exception("Password reset email failed for user %s", user.pk)
        messages.success(
            request,
            "If an active account matches that email, a reset link has been sent.",
        )
        return redirect("marketplace:login")
    return render(request, "marketplace/password_reset_request.html", {"form": form})


@require_http_methods(["GET", "POST"])
def password_reset_confirm(request, token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    reset_token = ResetToken.objects.filter(token_hash=token_hash).first()
    valid_link = reset_token is not None and reset_token.is_valid
    if not valid_link:
        return render(request, "marketplace/password_reset_invalid.html", status=400)
    form = SetPasswordForm(reset_token.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            form.save()
            ResetToken.objects.filter(user=reset_token.user, used=False).update(
                used=True
            )
        messages.success(request, "Password changed. You can now log in.")
        return redirect("marketplace:login")
    return render(
        request,
        "marketplace/password_reset_confirm.html",
        {"form": form, "token": token},
    )


@require_http_methods(["GET"])
def reddit_feed(request):
    """Display recent Django discussions fetched from Reddit's public API."""

    posts = []
    feed_error = None
    try:
        posts = get_reddit_posts("django", limit=8)
    except RedditFeedError:
        logger.warning("Reddit feed unavailable", exc_info=True)
        feed_error = (
            "We could not retrieve the latest posts right now. "
            "Please try again later."
        )
    return render(
        request,
        "marketplace/reddit_feed.html",
        {"posts": posts, "feed_error": feed_error},
    )
