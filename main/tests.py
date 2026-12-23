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
import io
import os
import zipfile
from unittest import mock
from unittest.mock import patch

from django.test import TestCase, Client, override_settings
from main.forms import CommunityForm
from main.views import EntryView
from django.contrib.auth import get_user_model
from main.models import State, Organization, Membership, Drive, CommunityEntry, Address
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
            "/api/entry/mi/",
            {
                "entry_name": "My community",
                "user_name": "Jane",
                "cultural_interests": "Parks",
                "block_groups": ["260000000001"],
                "census_blocks_polygon": {
                    "type": "Polygon",
                    "coordinates": [[[-84, 42], [-84, 43], [-83, 43], [-83, 42], [-84, 42]]],
                },
                "population": 100,
                "tags": ["public transit"],
                "address": {"street": "1 Main St", "city": "Lansing", "state": "MI", "zipcode": "48901"},
                # none of these may be chosen by the request
                "user": 0,
                "admin_approved": False,
                "entry_ID": "11111111-1111-1111-1111-111111111111",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201, response.content)
        entry = CommunityEntry.objects.get()
        self.assertEqual(entry.user, user)
        self.assertNotEqual(str(entry.entry_ID), "11111111-1111-1111-1111-111111111111")
        self.assertEqual(response.json()["submission_url"], f"/submission/thanks/{entry.entry_ID}/mi")
        self.assertEqual([tag.name for tag in entry.tags.all()], ["public transit"])
        self.assertEqual([unit.census_id for unit in entry.block_groups.all()], ["260000000001"])
        self.assertEqual(entry.census_blocks_polygon.extent, (-84, 42, -83, 43))
        self.assertEqual(entry.signature_set.count(), 1)
        self.assertEqual(Address.objects.get().city, "Lansing")


@override_settings(
    SECURE_SSL_REDIRECT=False,
    STORAGES={
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
        "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    },
)
class PrivacyAndInjectionTests(TestCase):
    POLYGON = "SRID=4326;POLYGON((-74 40,-74 41,-73 41,-73 40,-74 40))"

    def setUp(self):
        User = get_user_model()
        self.state = State.objects.create(name="New York", abbr="NY")
        self.author = User.objects.create_user("author", "author@example.com", "pw")
        self.admin = User.objects.create_user("admin", "admin@example.com", "pw")
        self.outsider = User.objects.create_user("outsider", "outsider@example.com", "pw")
        self.org = Organization.objects.create(name="Org", slug="org", states=["NY"])
        self.other_org = Organization.objects.create(name="Other", slug="other", states=["NY"])
        Membership.objects.create(member=self.admin, organization=self.org)
        Membership.objects.create(member=self.outsider, organization=self.other_org)
        self.drive = Drive.objects.create(
            name="Secret", slug="secret", organization=self.org, state="NY", private=True
        )
        self.entry = CommunityEntry.objects.create(
            user=self.author, user_name="Author Name", entry_name="Hidden community",
            drive=self.drive, organization=self.org, state="ny", state_obj=self.state,
            private=True, census_blocks_polygon=self.POLYGON, cultural_interests="x",
        )

    def exports(self):
        """The body of every export that could include the private community."""
        bodies = [self.client.post("/multiexport/NY/geo/", {"cois": '["all"]'}).content]
        for path in ("/multiexport/drive/secret/geo/", "/multiexport/org/org/geo/"):
            content = self.client.get(path).content
            if content.startswith(b"PK"):
                with zipfile.ZipFile(io.BytesIO(content)) as archive:
                    content = b"".join(archive.read(name) for name in archive.namelist())
            bodies.append(content)
        return bodies

    def assert_hidden(self):
        for body in self.exports():
            self.assertNotIn(b"Hidden community", body)
        self.assertNotContains(self.client.get("/api/maps/partner/org/secret/"), "Hidden community")
        self.assertEqual(self.client.get(f"/submission/{self.entry.entry_ID}").status_code, 404)
        response = self.client.get("/export/geojson/", {"map_id": self.entry.entry_ID})
        self.assertEqual(response.status_code, 404)

    def test_private_community_is_hidden_from_visitors_and_outsiders(self):
        self.assert_hidden()
        self.client.force_login(self.outsider)
        self.assert_hidden()

    def test_private_community_is_open_to_its_author_and_admins(self):
        for user in (self.author, self.admin):
            self.client.force_login(user)
            self.assertEqual(self.client.get(f"/submission/{self.entry.entry_ID}").status_code, 200)
            self.assertContains(self.client.get("/api/maps/partner/org/secret/"), "Hidden community")

    def test_partial_id_opens_nothing(self):
        self.client.force_login(self.author)
        partial = str(self.entry.entry_ID)[:8]
        self.assertEqual(self.client.get(f"/submission/{partial}").status_code, 404)

    def test_drive_must_belong_to_the_organization_in_the_address(self):
        self.client.force_login(self.outsider)
        self.assertEqual(self.client.get("/map/p/other/secret/").status_code, 404)

    def test_drive_text_and_tags_are_escaped(self):
        attack = "</script><img src=x onerror=alert(1)>"
        self.drive.opt_redist_title = "About"
        self.drive.opt_redist_info = self.drive.opt_criteria_info = attack
        self.drive.opt_coi_def_info = attack
        self.drive.save()
        self.entry.tags.add(attack)
        self.assertNotContains(self.client.get("/drive/secret/"), attack)
        self.client.force_login(self.outsider)
        self.assertNotContains(self.client.get("/entry/ny/"), attack)

    def post_entry(self, path, **extra):
        return self.client.post(path, {
            "entry_name": "Forged",
            "user_name": "Someone",
            "cultural_interests": "Parks",
            "block_groups": ["360000000001"],
            "census_blocks_polygon": {
                "type": "Polygon",
                "coordinates": [[[-74, 40], [-74, 41], [-73, 41], [-73, 40], [-74, 40]]],
            },
            "population": 1,
            **extra,
        }, content_type="application/json")

    def test_submitter_cannot_choose_author_organization_or_drive(self):
        for key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "PERSPECTIVE_API_KEY"):
            os.environ.pop(key, None)
        self.client.force_login(self.outsider)
        with self.settings(SKIP_UNCONFIGURED_SERVICES=True, CHECK_CAPTCHA_SUBMIT=False), \
                patch.dict(os.environ, {"AUDIT_SECRET": "test"}):
            self.post_entry(
                "/api/entry/ny/", user=self.author.pk, organization=self.org.pk, drive=self.drive.pk
            )
        forged = CommunityEntry.objects.get(entry_name="Forged")
        self.assertEqual(forged.user, self.outsider)
        self.assertIsNone(forged.organization)
        self.assertIsNone(forged.drive)

    def test_uninvited_user_cannot_post_to_a_private_drive(self):
        self.client.force_login(self.outsider)
        self.assertEqual(self.post_entry("/api/entry/ny/drive/secret/").status_code, 403)
        self.assertFalse(CommunityEntry.objects.filter(entry_name="Forged").exists())

    def test_flagged_entry_stays_hidden_in_a_public_drive(self):
        public_drive = Drive.objects.create(name="Open", state="NY", organization=self.org)
        for key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
            os.environ.pop(key, None)
        self.client.force_login(self.outsider)
        scores = {
            name: {"summaryScore": {"value": 1}}
            for name in ("TOXICITY", "IDENTITY_ATTACK", "INSULT", "PROFANITY", "THREAT")
        }
        environment = {"AUDIT_SECRET": "test", "PERSPECTIVE_API_KEY": "test"}
        with self.settings(SKIP_UNCONFIGURED_SERVICES=True, CHECK_CAPTCHA_SUBMIT=False), \
                patch.dict(os.environ, environment), \
                patch("main.entry_submission.discovery.build") as build:
            analyze = build.return_value.comments.return_value.analyze.return_value
            analyze.execute.return_value = {"attributeScores": scores}
            self.post_entry(f"/api/entry/ny/drive/{public_drive.slug}/")
        entry = CommunityEntry.objects.get(entry_name="Forged")
        self.assertEqual(entry.drive, public_drive)
        self.assertFalse(entry.admin_approved)

    def test_adding_a_hidden_entry_to_a_drive_keeps_it_hidden(self):
        public_drive = Drive.objects.create(name="Open", state="NY", organization=self.org)
        State.objects.get_or_create(abbr="NY", defaults={"name": "New York"})
        entry = CommunityEntry.objects.create(user=self.outsider, state="ny", admin_approved=False)
        Address.objects.create(entry=entry)
        self.client.force_login(self.outsider)
        self.client.post(f"/api/submissions/{entry.entry_ID}/drive/", {"drive_id": str(public_drive.id)})
        entry.refresh_from_db()
        self.assertEqual(entry.drive, public_drive)
        self.assertFalse(entry.admin_approved)

