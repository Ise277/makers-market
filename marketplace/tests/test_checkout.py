"""Session cart, atomic checkout, invoice email, and order access tests."""

from decimal import Decimal

from django.core import mail
from django.urls import reverse

from marketplace.cart import Cart
from marketplace.models import Order, Product

from .base import MarketTestCase


class CartAndCheckoutTests(MarketTestCase):
    def setUp(self):
        self.vendor = self.make_user("seller", "Vendors")
        self.buyer = self.make_user("customer", "Buyers")
        self.other_buyer = self.make_user("other-customer", "Buyers")
        self.store = self.make_store(self.vendor, "Chosen 4 Beyond")
        self.product = self.make_product(self.store)
        self.add_url = reverse("marketplace:cart_add", args=(self.product.pk,))

    def add_to_cart(self, quantity=1):
        return self.client.post(self.add_url, {"quantity": quantity})

    def test_anonymous_add_to_cart_requires_login(self):
        response = self.add_to_cart()
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("marketplace:login"), response.url)

    def test_vendor_cannot_use_buyer_cart_even_with_direct_url(self):
        self.login(self.vendor)
        response = self.add_to_cart()
        self.assertEqual(response.status_code, 403)

    def test_cart_add_aggregates_quantities_in_session(self):
        self.login(self.buyer)
        self.add_to_cart(2)
        response = self.add_to_cart(1)
        self.assertRedirects(response, self.product.get_absolute_url())
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 3)
        cart = Cart(self.client)
        self.assertEqual(len(cart), 3)

    def test_cart_rejects_more_than_stock(self):
        self.login(self.buyer)
        response = self.add_to_cart(self.product.stock + 1)
        self.assertRedirects(response, self.product.get_absolute_url())
        self.assertNotIn("cart", self.client.session)

    def test_cart_update_and_remove_modify_session(self):
        self.login(self.buyer)
        self.add_to_cart(2)
        self.client.post(
            reverse("marketplace:cart_update", args=(self.product.pk,)),
            {"quantity": 4},
        )
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 4)
        self.client.post(reverse("marketplace:cart_remove", args=(self.product.pk,)))
        self.assertEqual(self.client.session["cart"], {})

    def test_cart_persists_across_requests_and_calculates_total(self):
        self.login(self.buyer)
        self.add_to_cart(2)
        response = self.client.get(reverse("marketplace:cart_detail"))
        self.assertContains(response, "Sneakers")
        self.assertContains(response, "$60.00")
        self.assertContains(response, "Chosen 4 Beyond")

    def test_successful_checkout_creates_order_reduces_stock_clears_cart_and_emails(self):
        self.login(self.buyer)
        self.add_to_cart(2)
        response = self.client.post(reverse("marketplace:checkout"))
        order = Order.objects.get()
        self.assertRedirects(response, order.get_absolute_url())
        self.assertEqual(order.total, Decimal("60.00"))
        self.assertEqual(order.email, self.buyer.email)
        self.assertNotIn("cart", self.client.session)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 6)
        item = order.items.get()
        self.assertEqual(item.product_name, "Sneakers")
        self.assertEqual(item.store_name, "Chosen 4 Beyond")
        self.assertEqual(item.unit_price, Decimal("30.00"))
        self.assertEqual(len(mail.outbox), 1)
        email = mail.outbox[0]
        self.assertEqual(email.subject, "Your Makers Market invoice")
        self.assertEqual(email.from_email, "no-reply@makersmarket.local")
        self.assertEqual(email.to, [self.buyer.email])
        self.assertIn(f"Order: {order.order_number}", email.body)
        self.assertIn("2 × Sneakers (Chosen 4 Beyond) — $60.00", email.body)
        self.assertIn("Total: $60.00", email.body)
        self.assertIn("Thank you for shopping at Makers Market.", email.body)
        for internal_text in ("QuerySet", "OrderItem", "Product object", "csrf", "pk="):
            self.assertNotIn(internal_text, email.body)

    def test_checkout_rejects_stock_change_without_creating_order(self):
        self.login(self.buyer)
        self.add_to_cart(5)
        self.product.stock = 2
        self.product.save()
        response = self.client.post(reverse("marketplace:checkout"), follow=True)
        self.assertContains(response, "Only 2 unit(s)")
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 5)
        self.assertEqual(len(mail.outbox), 0)

    def test_checkout_rejects_product_hidden_after_adding(self):
        self.login(self.buyer)
        self.add_to_cart()
        Product.objects.filter(pk=self.product.pk).update(is_active=False)
        self.client.post(reverse("marketplace:checkout"))
        self.assertEqual(Order.objects.count(), 0)
        self.assertIn("cart", self.client.session)

    def test_empty_cart_cannot_create_order(self):
        self.login(self.buyer)
        self.client.post(reverse("marketplace:checkout"))
        self.assertEqual(Order.objects.count(), 0)

    def test_other_buyer_cannot_read_order_by_url(self):
        self.login(self.buyer)
        self.add_to_cart()
        self.client.post(reverse("marketplace:checkout"))
        order = Order.objects.get()
        self.login(self.other_buyer)
        response = self.client.get(order.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_invoice_keeps_product_snapshot_after_vendor_edit(self):
        self.login(self.buyer)
        self.add_to_cart()
        self.client.post(reverse("marketplace:checkout"))
        order = Order.objects.get()
        self.product.name = "Renamed later"
        self.product.price = Decimal("99.00")
        self.product.save()
        item = order.items.get()
        self.assertEqual(item.product_name, "Sneakers")
        self.assertEqual(item.unit_price, Decimal("30.00"))
        self.assertEqual(order.total, Decimal("30.00"))
