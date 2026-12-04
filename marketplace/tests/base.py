"""Shared factories; every test uses its own isolated database."""

from django.contrib.auth.models import Group, User
from django.test import TestCase

from marketplace.models import Product, Store


class MarketTestCase(TestCase):
    password = "Strong-pass-9274!"

    def make_user(self, username, role):
        user = User.objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password=self.password,
        )
        user.groups.add(Group.objects.get(name=role))
        return user

    def make_store(self, owner, name="Field Notes"):
        return Store.objects.create(
            owner=owner,
            name=name,
            description="Useful goods made in small batches.",
        )

    def make_product(self, store, name="Sneakers", stock=8):
        return Product.objects.create(
            store=store,
            name=name,
            description="A durable everyday product.",
            price="30.00",
            stock=stock,
        )

    def login(self, user):
        self.client.force_login(user)
