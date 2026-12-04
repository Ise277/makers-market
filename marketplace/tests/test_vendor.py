"""Vendor CRUD, ownership boundaries, catalogue visibility, and templates."""

from django.urls import reverse

from marketplace.models import Product, Store

from .base import MarketTestCase


class VendorWorkflowTests(MarketTestCase):
    def setUp(self):
        self.vendor = self.make_user("maker", "Vendors")
        self.other_vendor = self.make_user("other", "Vendors")
        self.buyer = self.make_user("buyer", "Buyers")
        self.store = self.make_store(self.vendor)
        self.product = self.make_product(self.store)

    def test_anonymous_user_is_sent_to_login(self):
        response = self.client.get(reverse("marketplace:vendor_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("marketplace:login"), response.url)

    def test_buyer_gets_403_for_vendor_dashboard_and_direct_create_url(self):
        self.login(self.buyer)
        dashboard = self.client.get(reverse("marketplace:vendor_dashboard"))
        create = self.client.get(
            reverse("marketplace:product_create", args=(self.store.pk,))
        )
        self.assertEqual(dashboard.status_code, 403)
        self.assertEqual(create.status_code, 403)

    def test_buyer_navigation_hides_vendor_shop_option(self):
        self.login(self.buyer)
        response = self.client.get(reverse("marketplace:home"))
        self.assertNotContains(response, "My shop")
        self.assertNotContains(response, reverse("marketplace:vendor_dashboard"))

    def test_vendor_navigation_exposes_shop_and_hides_buyer_cart(self):
        self.login(self.vendor)
        response = self.client.get(reverse("marketplace:vendor_dashboard"))
        self.assertContains(response, "My shop")
        self.assertNotContains(response, reverse("marketplace:cart_detail"))

    def test_vendor_creates_owned_store(self):
        self.login(self.vendor)
        response = self.client.post(
            reverse("marketplace:store_create"),
            {"name": "Clay Studio", "description": "Small ceramic runs."},
        )
        store = Store.objects.get(name="Clay Studio")
        self.assertRedirects(response, store.get_absolute_url())
        self.assertEqual(store.owner, self.vendor)

    def test_duplicate_store_name_for_same_owner_is_invalid(self):
        self.login(self.vendor)
        response = self.client.post(
            reverse("marketplace:store_create"),
            {"name": self.store.name, "description": "Duplicate"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Store.objects.filter(owner=self.vendor).count(), 1)

    def test_vendor_updates_own_store(self):
        self.login(self.vendor)
        response = self.client.post(
            reverse("marketplace:store_update", args=(self.store.pk,)),
            {"name": "Updated Field Notes", "description": "Updated text."},
        )
        self.store.refresh_from_db()
        self.assertRedirects(response, self.store.get_absolute_url())
        self.assertEqual(self.store.name, "Updated Field Notes")

    def test_other_vendor_cannot_update_or_delete_store(self):
        self.login(self.other_vendor)
        update = self.client.get(
            reverse("marketplace:store_update", args=(self.store.pk,))
        )
        delete = self.client.post(
            reverse("marketplace:store_delete", args=(self.store.pk,))
        )
        self.assertEqual(update.status_code, 404)
        self.assertEqual(delete.status_code, 404)
        self.assertTrue(Store.objects.filter(pk=self.store.pk).exists())

    def test_vendor_creates_product_in_owned_store(self):
        self.login(self.vendor)
        response = self.client.post(
            reverse("marketplace:product_create", args=(self.store.pk,)),
            {
                "name": "Notebook",
                "description": "Recycled paper.",
                "price": "12.50",
                "stock": "20",
                "is_active": "on",
            },
        )
        product = Product.objects.get(name="Notebook")
        self.assertRedirects(response, product.get_absolute_url())
        self.assertEqual(product.store, self.store)

    def test_duplicate_product_name_in_same_store_is_invalid(self):
        self.login(self.vendor)
        response = self.client.post(
            reverse("marketplace:product_create", args=(self.store.pk,)),
            {
                "name": self.product.name,
                "description": "Duplicate",
                "price": "20.00",
                "stock": "3",
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already has a product")
        self.assertEqual(Product.objects.filter(store=self.store).count(), 1)

    def test_invalid_product_price_is_not_saved(self):
        self.login(self.vendor)
        response = self.client.post(
            reverse("marketplace:product_create", args=(self.store.pk,)),
            {
                "name": "Bad price",
                "description": "No",
                "price": "0",
                "stock": "2",
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Product.objects.filter(name="Bad price").exists())

    def test_other_vendor_cannot_edit_product_by_direct_url(self):
        self.login(self.other_vendor)
        response = self.client.post(
            reverse("marketplace:product_update", args=(self.product.pk,)),
            {
                "name": "Taken over",
                "description": "No",
                "price": "1.00",
                "stock": "1",
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 404)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, "Sneakers")

    def test_product_delete_get_does_not_delete_and_post_does(self):
        self.login(self.vendor)
        url = reverse("marketplace:product_delete", args=(self.product.pk,))
        self.client.get(url)
        self.assertTrue(Product.objects.filter(pk=self.product.pk).exists())
        self.client.post(url)
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())

    def test_inactive_product_is_hidden_from_buyers_but_visible_to_owner(self):
        self.product.is_active = False
        self.product.save()
        public_response = self.client.get(self.product.get_absolute_url())
        self.login(self.vendor)
        owner_response = self.client.get(self.product.get_absolute_url())
        self.assertEqual(public_response.status_code, 404)
        self.assertEqual(owner_response.status_code, 200)

    def test_catalogue_search_finds_store_name(self):
        response = self.client.get(reverse("marketplace:home"), {"q": "Field Notes"})
        self.assertContains(response, self.product.name)
        response = self.client.get(reverse("marketplace:home"), {"q": "no-match"})
        self.assertNotContains(response, self.product.name)
