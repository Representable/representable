from django.core import mail
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from .models import (
    Organization,
    Membership,
    Drive,
    AllowList,
    CommunityEntry,
)
from django.urls import reverse, reverse_lazy


class OrganizationAdminTest(TestCase):
    fixtures = ["single_org.json"]

    def setUp(self):
        self.client = Client()
        self.user = get_user_model().objects.get_or_create(
            username="test_user"
        )[0]
        self.client.force_login(self.user)

    def tearDown(self):
        self.client.logout()
        self.user.delete()

    def test_create_organization_template(self):
        "Test creating organization with view"
        data = {
            "name": "Test Organization",
            "description": "Description",
            "ext_link": "",
            "states": ["NJ"],
        }
        response = self.client.post(reverse("main:api_create_organization"), data)

        self.assertEqual(response.status_code, 201)
        organization = Organization.objects.get(pk=response.json()["id"])
        self.assertTrue(self.user.is_org_admin(organization.pk))

    def test_organization_dashboard_home(self):
        "Test the dashboard home page"
        org = Organization.objects.create(name="Test Organization", states=["NJ"])
        Membership.objects.create(member=self.user, organization=org, is_org_admin=True)

        self.response = self.client.get(
            reverse("main:home_org", kwargs=org.get_url_kwargs())
        )
        self.assertTrue(self.response.context["user"].is_active)
        self.assertEqual(self.response.status_code, 200)

    def test_org_absolute_url(self):
        "Test the absolute url of an organization"
        org = Organization.objects.get(id=1)
        self.response = self.client.get(org.get_absolute_url())
        self.assertTrue(self.response.context["user"].is_active)
        self.assertEqual(self.response.status_code, 200)

    def test_dashboard_drive_page(self):
        "Test the dashboard drive page"
        org = Organization.objects.get(id=1)
        drive = Drive.objects.get(id="33345339-1fd6-4778-828d-f965192fcb28")
        drive_url = reverse(
            "main:drive_home",
            kwargs={"pk": org.id, "slug": org.slug, "cam_pk": drive.id},
        )

        self.response = self.client.get(drive_url)
        self.assertTrue(self.response.context["user"].is_active)
        self.assertEqual(self.response.status_code, 200)

    def test_dashboard_drive_map(self):
        org = Organization.objects.get(id=1)
        drive = Drive.objects.get(id="33345339-1fd6-4778-828d-f965192fcb28")
        drive_url = reverse(
            "main:partner_map", kwargs={"slug": org.slug, "drive": drive.slug}
        )

        self.response = self.client.get(drive_url)
        self.assertTrue(self.response.context["user"].is_active)
        self.assertEqual(self.response.status_code, 200)

    def test_removing_allowlist_email_keeps_the_drive(self):
        "Django 4+ DeleteView skips delete(), which would delete the drive"
        drive = Drive.objects.get(id="33345339-1fd6-4778-828d-f965192fcb28")
        org = drive.organization
        Membership.objects.create(member=self.user, organization=org)
        allowlist_entry = AllowList.objects.create(
            email="invitee@example.com", organization=org, drive=drive
        )
        delete_url = reverse(
            "main:api_allowlist_entry", args=[org.id, drive.id, allowlist_entry.id]
        )

        response = self.client.delete(delete_url)

        self.assertEqual(response.status_code, 204)
        self.assertTrue(Drive.objects.filter(id=drive.id).exists())
        self.assertFalse(
            AllowList.objects.filter(id=allowlist_entry.id).exists()
        )


class OrganizationMemberTest(TestCase):
    fixtures = ["single_org.json"]

    def setUp(self):
        self.client = Client()
        self.user = get_user_model().objects.get_or_create(
            username="test_member"
        )[0]
        self.client.force_login(self.user)

    def tearDown(self):
        self.client.logout()
        self.user.delete()

    def test_organization_dashboard_home(self):
        org = Organization.objects.get(id=1)

        self.response = self.client.get(
            reverse("main:home_org", kwargs=org.get_url_kwargs())
        )
        self.assertEqual(self.response.status_code, 403)

    def test_org_absolute_url(self):
        "Test the absolute url of an organization"
        org = Organization.objects.get(id=1)
        self.response = self.client.get(org.get_absolute_url())
        self.assertEqual(self.response.status_code, 403)

    def test_dashboard_drive_page(self):
        "Test the dashboard drive page"
        org = Organization.objects.get(id=1)
        drive = Drive.objects.get(id="33345339-1fd6-4778-828d-f965192fcb28")
        drive_url = reverse(
            "main:drive_home",
            kwargs={"pk": org.id, "slug": org.slug, "cam_pk": drive.id},
        )

        self.response = self.client.get(drive_url)
        self.assertEqual(self.response.status_code, 403)

    def test_dashboard_drive_map(self):
        "Tests the drive map page (accessible to non admins)"
        org = Organization.objects.get(id=1)
        drive = Drive.objects.get(id="33345339-1fd6-4778-828d-f965192fcb28")
        drive_url = reverse(
            "main:partner_map", kwargs={"slug": org.slug, "drive": drive.slug}
        )

        self.response = self.client.get(drive_url)
        self.assertTrue(self.response.context["user"].is_active)
        self.assertEqual(self.response.status_code, 200)


class OtherOrganizationAdminTest(TestCase):
    "An admin of one organization cannot reach another organization's data"

    fixtures = ["single_org.json"]

    def setUp(self):
        self.user = get_user_model().objects.create(username="other_admin")
        self.client.force_login(self.user)
        self.own_org = Organization.objects.create(
            name="Other Organization", states=["MI"]
        )
        Membership.objects.create(member=self.user, organization=self.own_org)
        self.own_drive = Drive.objects.create(
            name="Own drive", state="MI", organization=self.own_org
        )
        self.drive = Drive.objects.get(
            id="33345339-1fd6-4778-828d-f965192fcb28"
        )
        self.invitee = AllowList.objects.create(
            email="invitee@me.com",
            organization=self.drive.organization,
            drive=self.drive,
        )

    def drive_url(self, name, drive):
        "URL under the user's own organization for the given drive"
        kwargs = self.own_org.get_url_kwargs()
        kwargs["cam_pk"] = drive.id
        return reverse("main:" + name, kwargs=kwargs)

    def api_url(self, name, drive, *more_args, organization=None):
        organization = organization or self.own_org
        return reverse("main:" + name, args=[organization.id, drive.id, *more_args])

    def test_drive_pages_refused(self):
        for name in ["drive_home", "update_drive", "manage_allowlist"]:
            with self.subTest(name=name):
                url = self.drive_url(name, self.drive)
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_other_drive_through_own_organization_refused(self):
        drive = self.drive
        for method, url in [
            ("get", self.api_url("api_managed_drive", drive)),
            ("patch", self.api_url("api_managed_drive", drive)),
            ("delete", self.api_url("api_managed_drive", drive)),
            ("get", self.api_url("api_allowlist", drive)),
            ("post", self.api_url("api_allowlist", drive)),
            ("post", self.api_url("api_allowlist_upload", drive)),
            ("delete", self.api_url("api_allowlist_entry", drive, self.invitee.id)),
            ("delete", self.api_url("api_allowlist_entry", self.own_drive, self.invitee.id)),
        ]:
            with self.subTest(method=method, url=url):
                self.assertEqual(getattr(self.client, method)(url).status_code, 404)
        self.assertTrue(Drive.objects.filter(pk=drive.pk).exists())
        self.assertTrue(AllowList.objects.filter(pk=self.invitee.pk).exists())

    def test_other_organization_refused(self):
        "Every endpoint under an organization the user does not administer"
        organization = self.drive.organization
        requests_refused = [
            (method, reverse("main:" + name, args=[organization.id]))
            for name, methods in [
                ("api_managed_organization", ["get", "patch", "delete"]),
                ("api_members", ["get", "post"]),
                ("api_create_drive", ["post"]),
            ]
            for method in methods
        ] + [
            (method, self.api_url(name, self.drive, *more, organization=organization))
            for name, methods, more in [
                ("api_managed_drive", ["get", "patch", "delete"], []),
                ("api_allowlist", ["get", "post"], []),
                ("api_allowlist_upload", ["post"], []),
                ("api_allowlist_entry", ["delete"], [self.invitee.id]),
            ]
            for method in methods
        ]
        for signed_in in [True, False]:
            if not signed_in:
                self.client.logout()
            for method, url in requests_refused:
                with self.subTest(signed_in=signed_in, method=method, url=url):
                    self.assertEqual(getattr(self.client, method)(url).status_code, 403)
        self.assertTrue(Organization.objects.filter(pk=organization.pk).exists())
        self.assertTrue(Drive.objects.filter(pk=self.drive.pk).exists())
        self.assertTrue(AllowList.objects.filter(pk=self.invitee.pk).exists())


class DashboardApiTest(TestCase):
    "What an admin can do with their own organization"

    def setUp(self):
        self.user = get_user_model().objects.create(username="admin", email="admin@example.com")
        self.client.force_login(self.user)
        self.organization = Organization.objects.create(name="Own Organization", states=["MI"])
        Membership.objects.create(member=self.user, organization=self.organization)
        self.drive_data = {"name": "New drive", "state": "MI", "description": "About it"}

    def create_drive(self):
        url = reverse("main:api_create_drive", args=[self.organization.id])
        return self.client.post(url, self.drive_data, content_type="application/json")

    def test_creating_a_drive_needs_a_verified_email(self):
        self.assertEqual(self.create_drive().status_code, 403)
        self.assertFalse(Drive.objects.exists())

        self.user.emailaddress_set.create(email=self.user.email, verified=True)

        self.assertEqual(self.create_drive().status_code, 201)
        self.assertEqual(Drive.objects.get().organization, self.organization)

    def test_custom_redistricting_texts_are_all_or_nothing(self):
        self.user.emailaddress_set.create(email=self.user.email, verified=True)
        self.drive_data["opt_redist_title"] = "Only a title"

        response = self.create_drive()

        self.assertEqual(response.status_code, 400)
        self.assertIn("opt_redist_title", response.json())

    def test_editing_an_organization_cannot_change_its_states(self):
        url = reverse("main:api_managed_organization", args=[self.organization.id])

        response = self.client.patch(
            url, {"name": "Renamed", "states": ["NJ"]}, content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        self.organization.refresh_from_db()
        self.assertEqual(self.organization.name, "Renamed")
        self.assertEqual(self.organization.states, ["MI"])

    def test_inviting_an_address_emails_it_once(self):
        drive = Drive.objects.create(name="Drive", state="MI", organization=self.organization)
        url = reverse("main:api_allowlist", args=[self.organization.id, drive.id])

        for _ in range(2):
            self.client.post(url, {"email": "guest@example.com"})

        self.assertEqual(AllowList.objects.filter(drive=drive).count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_adding_an_unknown_admin_is_refused(self):
        url = reverse("main:api_members", args=[self.organization.id])

        response = self.client.post(url, {"email": "nobody@example.com"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Membership.objects.filter(organization=self.organization).count(), 1)
