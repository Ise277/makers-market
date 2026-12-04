"""Named URL resolution, CSRF, and static-file discovery."""

from django.contrib.staticfiles import finders
from django.test import SimpleTestCase
from django.urls import resolve, reverse

from marketplace import views

from .base import MarketTestCase


class RouteTests(SimpleTestCase):
    def test_core_named_routes_resolve_to_expected_views(self):
        cases = (
            ("marketplace:home", [], "/", views.home),
            ("marketplace:register", [], "/register/", views.register),
            ("marketplace:store_create", [], "/shop/stores/new/", views.store_create),
            ("marketplace:product_detail", [3], "/products/3/", views.product_detail),
            ("marketplace:cart_detail", [], "/cart/", views.cart_detail),
            ("marketplace:checkout", [], "/checkout/", views.checkout),
        )
        for name, args, path, view in cases:
            with self.subTest(name=name):
                self.assertEqual(reverse(name, args=args), path)
                self.assertEqual(resolve(path).func, view)

    def test_static_stylesheet_is_discoverable(self):
        self.assertIsNotNone(finders.find("marketplace/styles.css"))


class SecurityRenderingTests(MarketTestCase):
    def test_registration_contains_csrf_and_role_choices(self):
        response = self.client.get(reverse("marketplace:register"))
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, "Buyer")
        self.assertContains(response, "Vendor")

    def test_protected_destructive_form_contains_csrf(self):
        vendor = self.make_user("seller", "Vendors")
        store = self.make_store(vendor)
        product = self.make_product(store)
        self.login(vendor)
        response = self.client.get(reverse("marketplace:product_delete", args=(product.pk,)))
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, "Yes, remove it")
