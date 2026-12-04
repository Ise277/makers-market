"""Registration, login, groups, permissions, and password recovery."""

import hashlib
import re
from datetime import timedelta

from django.contrib.auth import authenticate
from django.contrib.auth.models import Group, Permission, User
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from marketplace.models import ResetToken

from .base import MarketTestCase


class RegistrationTests(MarketTestCase):
    def registration_data(self, username="new-user", account_type="buyer"):
        return {
            "username": username,
            "first_name": "New",
            "last_name": "User",
            "email": f"{username}@Example.com",
            "account_type": account_type,
            "password1": self.password,
            "password2": self.password,
        }

    def test_migration_created_groups_with_model_permissions(self):
        buyers = Group.objects.get(name="Buyers")
        vendors = Group.objects.get(name="Vendors")
        self.assertTrue(
            Permission.objects.filter(
                group=buyers,
                codename="add_order",
            ).exists()
        )
        self.assertTrue(
            Permission.objects.filter(
                group=vendors,
                codename="add_product",
            ).exists()
        )
        self.assertFalse(
            Permission.objects.filter(
                group=buyers,
                codename="add_product",
            ).exists()
        )

    def test_buyer_registration_hashes_password_and_assigns_group(self):
        response = self.client.post(
            reverse("marketplace:register"),
            self.registration_data(),
        )
        self.assertRedirects(response, reverse("marketplace:home"))
        user = User.objects.get(username="new-user")
        self.assertEqual(user.email, "new-user@example.com")
        self.assertTrue(user.groups.filter(name="Buyers").exists())
        self.assertTrue(user.check_password(self.password))
        self.assertNotEqual(user.password, self.password)

    def test_vendor_registration_enters_vendor_workspace(self):
        response = self.client.post(
            reverse("marketplace:register"),
            self.registration_data("vendor-new", "vendor"),
        )
        self.assertRedirects(response, reverse("marketplace:vendor_dashboard"))
        self.assertTrue(
            User.objects.get(username="vendor-new").groups.filter(
                name="Vendors"
            ).exists()
        )

    def test_duplicate_email_is_rejected_case_insensitively(self):
        User.objects.create_user("existing", "taken@example.com", self.password)
        data = self.registration_data()
        data["email"] = "TAKEN@example.com"
        response = self.client.post(reverse("marketplace:register"), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already uses this email")
        self.assertFalse(User.objects.filter(username="new-user").exists())

    def test_short_password_is_rejected(self):
        data = self.registration_data()
        data.update(password1="short", password2="short")
        response = self.client.post(reverse("marketplace:register"), data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="new-user").exists())

    def test_login_redirects_vendor_to_dashboard(self):
        self.make_user("vendor", "Vendors")
        response = self.client.post(
            reverse("marketplace:login"),
            {"username": "vendor", "password": self.password},
        )
        self.assertRedirects(response, reverse("marketplace:vendor_dashboard"))
        self.assertEqual(self.client.session.get_expiry_age(), 3600)

    def test_logout_requires_post(self):
        response = self.client.get(reverse("marketplace:logout"))
        self.assertEqual(response.status_code, 405)


class PasswordResetTests(MarketTestCase):
    def setUp(self):
        self.user = self.make_user("recover", "Buyers")
        self.url = reverse("marketplace:password_reset")

    def request_reset(self, email="recover@example.com"):
        return self.client.post(self.url, {"email": email}, follow=True)

    def test_reset_email_contains_expiring_link_and_database_stores_hash(self):
        response = self.request_reset()
        self.assertContains(response, "a reset link has been sent")
        self.assertEqual(len(mail.outbox), 1)
        match = re.search(r"/reset/([^/]+)/", mail.outbox[0].body)
        self.assertIsNotNone(match)
        raw_token = match.group(1)
        token = ResetToken.objects.get(user=self.user)
        self.assertEqual(
            token.token_hash,
            hashlib.sha256(raw_token.encode()).hexdigest(),
        )
        self.assertNotEqual(token.token_hash, raw_token)
        self.assertLessEqual(token.expires_at, timezone.now() + timedelta(minutes=30))

    def test_unknown_email_returns_same_message_without_leaking_account(self):
        response = self.request_reset("missing@example.com")
        self.assertContains(response, "If an active account matches")
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(ResetToken.objects.count(), 0)

    def test_valid_token_changes_password_and_cannot_be_reused(self):
        self.request_reset()
        raw_token = re.search(r"/reset/([^/]+)/", mail.outbox[0].body).group(1)
        url = reverse("marketplace:password_reset_confirm", args=(raw_token,))
        response = self.client.post(
            url,
            {"new_password1": "Another-strong-8642!", "new_password2": "Another-strong-8642!"},
        )
        self.assertRedirects(response, reverse("marketplace:login"))
        self.assertTrue(
            authenticate(username="recover", password="Another-strong-8642!")
        )
        self.assertFalse(authenticate(username="recover", password=self.password))
        self.assertTrue(ResetToken.objects.get(user=self.user).used)
        self.assertEqual(self.client.get(url).status_code, 400)

    def test_expired_token_is_rejected(self):
        token = ResetToken.objects.create(
            user=self.user,
            token_hash=hashlib.sha256(b"expired").hexdigest(),
            expires_at=timezone.now() - timedelta(seconds=1),
        )
        url = reverse("marketplace:password_reset_confirm", args=("expired",))
        self.assertEqual(self.client.get(url).status_code, 400)
        token.refresh_from_db()
        self.assertFalse(token.used)

    def test_new_request_invalidates_previous_token(self):
        self.request_reset()
        first = ResetToken.objects.get(user=self.user)
        self.request_reset()
        first.refresh_from_db()
        self.assertTrue(first.used)
        self.assertEqual(ResetToken.objects.filter(user=self.user, used=False).count(), 1)
