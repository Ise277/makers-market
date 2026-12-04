"""Part 2 API authentication, authorisation, formats, and resource tests."""

import base64
import json

from rest_framework import status
from rest_framework.test import APIClient

from marketplace.models import Product, Review, Store

from .base import MarketTestCase


class MarketplaceAPITests(MarketTestCase):
    def setUp(self):
        self.api = APIClient()
        self.vendor = self.make_user("vendor_api", "Vendors")
        self.other_vendor = self.make_user("other_vendor", "Vendors")
        self.buyer = self.make_user("buyer_api", "Buyers")
        self.store = self.make_store(self.vendor)
        self.product = self.make_product(self.store)
        self.review = Review.objects.create(
            product=self.product,
            author=self.buyer,
            rating=5,
            comment="Exactly as described.",
            verified=True,
        )
        self.stores_url = "/api/stores/"
        self.vendor_stores_url = f"/api/vendors/{self.vendor.pk}/stores/"
        self.products_url = f"/api/stores/{self.store.pk}/products/"
        self.reviews_url = f"/api/products/{self.product.pk}/reviews/"

    def basic(self, user):
        raw = f"{user.username}:{self.password}".encode()
        token = base64.b64encode(raw).decode()
        return {"HTTP_AUTHORIZATION": f"Basic {token}"}

    def post_json(self, url, user, payload):
        return self.api.post(
            url,
            data=json.dumps(payload),
            content_type="application/json",
            **self.basic(user),
        )

    def test_anonymous_store_request_is_unauthorised(self):
        response = self.api.get(self.stores_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("Basic", response["WWW-Authenticate"])

    def test_buyer_can_list_stores_as_json(self):
        response = self.api.get(self.stores_url, **self.basic(self.buyer))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.data[0]["name"], self.store.name)
        self.assertEqual(response.data[0]["owner"], self.vendor.username)

    def test_vendor_can_list_stores_for_specific_vendor(self):
        response = self.api.get(
            self.vendor_stores_url,
            **self.basic(self.vendor),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["owner_id"], self.vendor.pk)

    def test_vendor_store_endpoint_rejects_unknown_vendor(self):
        response = self.api.get(
            "/api/vendors/99999/stores/",
            **self.basic(self.buyer),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_vendor_store_endpoint_rejects_non_vendor_account(self):
        response = self.api.get(
            f"/api/vendors/{self.buyer.pk}/stores/",
            **self.basic(self.buyer),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_store_list_supports_xml_renderer(self):
        response = self.api.get(
            self.stores_url,
            HTTP_ACCEPT="application/xml",
            **self.basic(self.buyer),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("application/xml", response["Content-Type"])
        self.assertIn(b"<name>Field Notes</name>", response.content)
        self.assertIn(b"<owner>vendor_api</owner>", response.content)

    def test_vendor_can_create_owned_store(self):
        response = self.post_json(
            self.stores_url,
            self.vendor,
            {"name": "Clay Works", "description": "Small-batch ceramics."},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created = Store.objects.get(name="Clay Works")
        self.assertEqual(created.owner, self.vendor)
        self.assertEqual(response.data["owner"], self.vendor.username)

    def test_store_owner_cannot_be_assigned_to_another_user(self):
        response = self.post_json(
            self.stores_url,
            self.vendor,
            {
                "owner": self.other_vendor.pk,
                "name": "Honest ownership",
                "description": "The server assigns the owner.",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            Store.objects.get(name="Honest ownership").owner,
            self.vendor,
        )

    def test_buyer_cannot_create_store(self):
        response = self.post_json(
            self.stores_url,
            self.buyer,
            {"name": "Buyer shop", "description": "Not allowed."},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(Store.objects.filter(name="Buyer shop").exists())

    def test_anonymous_store_creation_is_unauthorised(self):
        response = self.api.post(
            self.stores_url,
            data=json.dumps({"name": "No auth", "description": "Denied"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_store_returns_validation_errors(self):
        response = self.post_json(
            self.stores_url,
            self.vendor,
            {"name": "", "description": ""},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertIn("description", response.data)

    def test_duplicate_store_name_returns_400_not_database_error(self):
        response = self.post_json(
            self.stores_url,
            self.vendor,
            {"name": self.store.name, "description": "Duplicate."},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already have a store", str(response.data))

    def test_store_creation_can_return_xml(self):
        response = self.api.post(
            self.stores_url,
            data=json.dumps(
                {"name": "XML shop", "description": "Rendered as XML."}
            ),
            content_type="application/json",
            HTTP_ACCEPT="application/xml",
            **self.basic(self.vendor),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("application/xml", response["Content-Type"])
        self.assertIn(b"<name>XML shop</name>", response.content)

    def test_buyer_retrieves_active_store_products(self):
        inactive = self.make_product(self.store, name="Hidden product")
        inactive.is_active = False
        inactive.save()
        response = self.api.get(self.products_url, **self.basic(self.buyer))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [item["name"] for item in response.data]
        self.assertIn(self.product.name, names)
        self.assertNotIn(inactive.name, names)

    def test_store_owner_retrieves_inactive_products(self):
        inactive = self.make_product(self.store, name="Hidden product")
        inactive.is_active = False
        inactive.save()
        response = self.api.get(self.products_url, **self.basic(self.vendor))
        names = [item["name"] for item in response.data]
        self.assertIn(inactive.name, names)

    def test_vendor_can_add_product_to_own_store(self):
        response = self.post_json(
            self.products_url,
            self.vendor,
            {
                "name": "Stoneware mug",
                "description": "Hand-finished mug.",
                "price": "24.50",
                "stock": 12,
                "is_active": True,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        product = Product.objects.get(name="Stoneware mug")
        self.assertEqual(product.store, self.store)
        self.assertEqual(str(product.price), "24.50")

    def test_buyer_cannot_add_product(self):
        response = self.post_json(
            self.products_url,
            self.buyer,
            {
                "name": "Buyer product",
                "description": "Denied.",
                "price": "10.00",
                "stock": 2,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_vendor_cannot_add_product_to_another_vendors_store(self):
        response = self.post_json(
            self.products_url,
            self.other_vendor,
            {
                "name": "Stolen shelf",
                "description": "Denied.",
                "price": "10.00",
                "stock": 2,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(Product.objects.filter(name="Stolen shelf").exists())

    def test_invalid_product_price_is_rejected(self):
        response = self.post_json(
            self.products_url,
            self.vendor,
            {
                "name": "Free sample",
                "description": "Invalid zero price.",
                "price": "0.00",
                "stock": 2,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("price", response.data)

    def test_duplicate_product_name_returns_400(self):
        response = self.post_json(
            self.products_url,
            self.vendor,
            {
                "name": self.product.name,
                "description": "Duplicate.",
                "price": "30.00",
                "stock": 2,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already has a product", str(response.data))

    def test_vendor_can_retrieve_reviews(self):
        response = self.api.get(self.reviews_url, **self.basic(self.vendor))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["rating"], 5)
        self.assertEqual(response.data[0]["author"], self.buyer.username)
        self.assertTrue(response.data[0]["verified"])

    def test_buyer_can_retrieve_reviews_as_xml(self):
        response = self.api.get(
            self.reviews_url,
            HTTP_ACCEPT="application/xml",
            **self.basic(self.buyer),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(b"<rating>5</rating>", response.content)
        self.assertIn(b"<verified>True</verified>", response.content)

    def test_unknown_product_reviews_return_404(self):
        response = self.api.get(
            "/api/products/99999/reviews/",
            **self.basic(self.vendor),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unsupported_api_method_returns_405(self):
        response = self.api.put(
            self.stores_url,
            data="{}",
            content_type="application/json",
            **self.basic(self.vendor),
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_logged_in_browser_can_use_session_authentication(self):
        self.api.force_login(self.buyer)
        response = self.api.get(self.stores_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
