from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from .models import (
    Organization,
    Membership,
    Drive,
    AllowList,
    CommunityEntry,
)
from main.forms import OrganizationForm, DriveForm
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
        self.response = self.client.post(
            "/dashboard/partners/create/", data, follow=True
        )
        self.assertTrue(self.response.context["user"].is_active)
        self.assertEqual(self.response.status_code, 200)

    def test_organization_dashboard_home(self):
        "Test the dashboard home page"
        data = {
            "name": "Test Organization",
            "description": "Description",
            "ext_link": "",
            "states": ["NJ"],
        }

        org_form = OrganizationForm(data)
        try:
            org = org_form.save()
        except Exception as e:
            print(e)

        # by default, make the user creating the org the admin
        admin = Membership(
            member=self.user, organization=org, is_org_admin=True,
        )
        try:
            admin.save()
        except Exception as e:
            print(e)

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
            "main:delete_allowlist",
            kwargs={"pk": org.id, "slug": org.slug, "cam_pk": drive.id},
        )

        response = self.client.post(delete_url, {"alid": allowlist_entry.id})

        self.assertEqual(response.status_code, 302)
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

    def test_drive_pages_refused(self):
        for name in [
            "drive_home",
            "update_drive",
            "delete_drive",
            "upload_allowlist",
            "manage_allowlist",
        ]:
            with self.subTest(name=name):
                url = self.drive_url(name, self.drive)
                self.assertEqual(self.client.get(url).status_code, 404)

    def test_delete_drive_refused(self):
        response = self.client.post(
            self.drive_url("delete_drive", self.drive)
        )
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Drive.objects.filter(pk=self.drive.pk).exists())

    def test_add_to_allowlist_refused(self):
        response = self.client.post(
            self.drive_url("manage_allowlist", self.drive),
            {"email": "intruder@me.com"},
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(
            AllowList.objects.filter(email="intruder@me.com").exists()
        )

    def test_delete_from_allowlist_refused(self):
        "Neither through the other drive's URL nor through the user's own"
        for drive in [self.drive, self.own_drive]:
            with self.subTest(drive=drive.name):
                response = self.client.post(
                    self.drive_url("delete_allowlist", drive),
                    {"alid": self.invitee.id},
                )
                self.assertEqual(response.status_code, 404)
                self.assertTrue(
                    AllowList.objects.filter(pk=self.invitee.pk).exists()
                )

    def test_entry_refused(self):
        entry = CommunityEntry.objects.create(
            user=get_user_model().objects.get(username="test_member"),
            organization=self.drive.organization,
            drive=self.drive,
        )
        view_url = reverse("main:dash_view_entry", kwargs={"pk": entry.pk})
        delete_url = reverse("main:dash_delete_entry", kwargs={"pk": entry.pk})

        self.assertEqual(self.client.get(view_url).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
        self.assertTrue(CommunityEntry.objects.filter(pk=entry.pk).exists())
