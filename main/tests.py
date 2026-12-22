#
# Copyright (c) 2019- Representable Team (Theodor Marcu, Lauren Johnston, Somya Arora, Kyle Barnes, Preeti Iyer).
#
# This file is part of Representable
# (see http://representable.org).
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.
#
import os
from unittest import mock

from django.test import TestCase, Client, override_settings
from main.forms import CommunityForm
from main.views import EntryView
from django.contrib.auth import get_user_model
from main.models import State, Organization, Membership
from django.core import mail

class UserTest(TestCase):
    """
    Unit tests for user sign-up, log-in, and log-out.
    """

    def setUp(self):
        """
        This function is called before every test.
        """
        self.client = Client()

        State.objects.create(
            name='Michigan',
            abbr='MI',
            content_news='<p>Test news content</p>',
            content_criteria='<p>Test criteria content</p>',
        )

    def testSimpleGet(self):
        """
        Test get main page, map page, and entry page.
        """
        # Check index page.
        print("Testing Index Page")
        response = self.client.get("/")
        # Check that response is 200 OK.
        self.assertEqual(response.status_code, 200)

        # Check review page.
        print("Testing Review Page")
        response = self.client.get("/review")
        self.assertEqual(response.status_code, 301)

        # Check entry page.
        # for some reason assertRedirects() was always failing.. need to look into
        print("Testing Entry Page")
        response = self.client.get("/entry/mi")
        self.assertEqual(response.status_code, 301)


    def testSimpleUser(self):
        """
        Test create user/login/logout.
        https://stackoverflow.com/questions/22457557/how-to-test-login-process
        """

        # Create a fake user.
        print("Testing Create User")
        self.user = get_user_model().objects.create_user(
            "johndoe", "john@doe.com", "johndoe"
        )

        # Fake user login.
        print("Testing User Login")
        self.client.login(username="johndoe", password="johndoe")
        response = self.client.get("/")
        self.assertTrue(response.context["user"].is_active)
        response = self.client.get("/entry/mi/")
        self.assertEqual(response.status_code, 200)

        # Fake user logout.
        print("Test User Logout")
        self.client.logout()

        # Destroy fake user.
        print("Test User Delete")
        self.user.delete()

    def test_failed_login_shows_error_on_login_page(self):
        response = self.client.post(
            "/accounts/login/",
            {"login": "nobody@example.com", "password": "wrong-password"},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("login_error", response.context)

    def test_create_drive_page_for_user_without_email_address(self):
        """Accounts made with createsuperuser have no EmailAddress row."""
        user = get_user_model().objects.create_superuser(
            "admin", "admin@test.com", "password"
        )
        org = Organization.objects.create(name="Org", states=["NJ"])
        Membership.objects.create(member=user, organization=org, is_org_admin=True)
        self.client.force_login(user)

        response = self.client.get(f"/dashboard/partners/{org.slug}-{org.pk}/drives/create/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(user.emailaddress_set.get().email, "admin@test.com")
        self.assertEqual(len(mail.outbox), 1)


@override_settings(CHECK_CAPTCHA_SUBMIT=False, SKIP_UNCONFIGURED_SERVICES=True)
class LocalSubmissionTest(TestCase):
    """Submitting a community without AWS, Perspective or reCAPTCHA keys."""

    @mock.patch.dict(os.environ, {"AUDIT_SECRET": "test"})
    def test_submission_redirects_to_the_new_community(self):
        for key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "PERSPECTIVE_API_KEY"):
            os.environ.pop(key, None)  # patch.dict restores these
        State.objects.create(name="Michigan", abbr="MI")
        user = get_user_model().objects.create_user("jane", "jane@test.com", "pw")
        self.client.force_login(user)
        polygon = "SRID=4326;POLYGON((-84 42,-84 43,-83 43,-83 42,-84 42))"

        response = self.client.post(
            "/entry/mi/",
            {
                "user": user.pk,
                "entry_ID": "11111111-1111-1111-1111-111111111111",
                "entry_name": "My community",
                "user_name": "Jane",
                "cultural_interests": "Parks",
                "economic_interests": "",
                "comm_activities": "",
                "other_considerations": "",
                "block_groups": "260000000001",
                "census_blocks": "",
                "census_blocks_polygon": polygon,
                "census_blocks_polygon_array": polygon,
                "population": 100,
            },
        )

        self.assertRedirects(
            response,
            "/submission/thanks/11111111-1111-1111-1111-111111111111/mi",
        )
