"""Verified and unverified buyer reviews with ownership enforcement."""

from django.urls import reverse

from marketplace.models import Order, OrderItem, Review

from .base import MarketTestCase


class ReviewTests(MarketTestCase):
    def setUp(self):
        self.vendor = self.make_user("seller", "Vendors")
        self.buyer = self.make_user("reviewer", "Buyers")
        self.other_buyer = self.make_user("other-reviewer", "Buyers")
        self.store = self.make_store(self.vendor)
        self.product = self.make_product(self.store)
        self.review_url = reverse("marketplace:review_create", args=(self.product.pk,))

    def create_review(self):
        return self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Well made and useful."},
        )

    def create_order(self, buyer):
        order = Order.objects.create(
            order_number=f"MM-20261204-{buyer.pk:08d}",
            buyer=buyer,
            email=buyer.email,
            total="30.00",
        )
        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            store_name=self.store.name,
            quantity=1,
            unit_price=self.product.price,
        )
        return order

    def test_review_without_purchase_is_unverified(self):
        self.login(self.buyer)
        response = self.create_review()
        self.assertRedirects(response, self.product.get_absolute_url())
        review = Review.objects.get()
        self.assertFalse(review.verified)
        self.assertContains(self.client.get(self.product.get_absolute_url()), "Unverified review")

    def test_review_after_purchase_is_verified(self):
        self.create_order(self.buyer)
        self.login(self.buyer)
        self.create_review()
        review = Review.objects.get()
        self.assertTrue(review.verified)
        self.assertContains(self.client.get(self.product.get_absolute_url()), "Verified purchase")

    def test_one_review_per_buyer_and_product(self):
        self.login(self.buyer)
        self.create_review()
        response = self.create_review()
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already reviewed")
        self.assertEqual(Review.objects.count(), 1)

    def test_vendor_cannot_create_buyer_review(self):
        self.login(self.vendor)
        response = self.client.post(
            self.review_url,
            {"rating": 4, "comment": "Trying to review my own item."},
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Review.objects.count(), 0)

    def test_other_buyer_cannot_edit_or_delete_review(self):
        self.login(self.buyer)
        self.create_review()
        review = Review.objects.get()
        self.login(self.other_buyer)
        edit = self.client.get(reverse("marketplace:review_update", args=(review.pk,)))
        delete = self.client.post(reverse("marketplace:review_delete", args=(review.pk,)))
        self.assertEqual(edit.status_code, 404)
        self.assertEqual(delete.status_code, 404)
        self.assertTrue(Review.objects.filter(pk=review.pk).exists())

    def test_review_update_recalculates_verification(self):
        self.login(self.buyer)
        self.create_review()
        review = Review.objects.get()
        self.create_order(self.buyer)
        response = self.client.post(
            reverse("marketplace:review_update", args=(review.pk,)),
            {"rating": 4, "comment": "Updated after receiving the product."},
        )
        self.assertRedirects(response, self.product.get_absolute_url())
        review.refresh_from_db()
        self.assertTrue(review.verified)
        self.assertEqual(review.rating, 4)

    def test_review_delete_requires_post_and_owner(self):
        self.login(self.buyer)
        self.create_review()
        review = Review.objects.get()
        url = reverse("marketplace:review_delete", args=(review.pk,))
        self.client.get(url)
        self.assertTrue(Review.objects.filter(pk=review.pk).exists())
        self.client.post(url)
        self.assertFalse(Review.objects.filter(pk=review.pk).exists())
