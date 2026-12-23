"""The account pages and the allauth API calls they make."""

import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse

API = "/_allauth/browser/v1"
PASSWORD = "a-long-enough-password-42"


class AccountTest(TestCase):
    def create_user(self):
        user = get_user_model().objects.create_user("person", "person@example.com", PASSWORD)
        user.emailaddress_set.create(email=user.email, verified=True, primary=True)
        return user

    def post(self, path, data):
        return self.client.post(API + path, data, content_type="application/json")

    def is_signed_in(self):
        return "_auth_user_id" in self.client.session

    def test_login_and_logout(self):
        self.create_user()

        wrong = self.post("/auth/login", {"email": "person@example.com", "password": "wrong"})
        self.assertEqual(wrong.status_code, 400)
        self.assertFalse(self.is_signed_in())

        self.post("/auth/login", {"email": "person@example.com", "password": PASSWORD})
        self.assertTrue(self.is_signed_in())

        self.client.delete(API + "/auth/session")
        self.assertFalse(self.is_signed_in())

    def test_signup_signs_in_and_sends_a_link_to_the_confirm_page(self):
        response = self.post("/auth/signup", {"email": "new@example.com", "password": PASSWORD})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.is_signed_in())
        link = re.search(r"/accounts/confirm-email/[^/\s]+/", mail.outbox[0].body).group()
        self.assertContains(self.client.get(link), "ConfirmEmailPage")

    def test_reset_link_hides_its_key_and_changes_the_password(self):
        user = self.create_user()
        self.post("/auth/password/request", {"email": user.email})
        link = re.search(r"/accounts/password/reset/key/\S+/", mail.outbox[0].body).group()

        response = self.client.get(link)

        self.assertRedirects(response, "/accounts/password/reset/key/set-password/")
        key = self.client.session["password_reset_key"]
        self.post("/auth/password/reset", {"key": key, "password": "another-long-password-7"})
        user.refresh_from_db()
        self.assertTrue(user.check_password("another-long-password-7"))

    def test_login_page_only_keeps_a_next_url_on_this_site(self):
        for next_url, kept in [("/review/", "/review/"), ("https://elsewhere.example/", "")]:
            with self.subTest(next_url=next_url):
                response = self.client.get(reverse("account_login"), {"next": next_url})
                self.assertContains(response, f'"next_url": "{kept}"')

    def test_signed_in_visitors_are_sent_on_from_the_login_page(self):
        self.client.force_login(self.create_user())

        self.assertRedirects(
            self.client.get(reverse("account_login")), "/", fetch_redirect_response=False
        )
