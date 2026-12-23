from django.test import TestCase

from main.models import Drive, Membership, Organization, State, User


class DrivePageApiTest(TestCase):
    def setUp(self):
        State.objects.create(name="New York", abbr="NY", content_news="<p>News</p>")
        administrator = User.objects.create_user(
            username="administrator", email="administrator@example.com"
        )
        self.organization = Organization.objects.create(
            name="Org", slug="org", states=["NY"]
        )
        Membership.objects.create(
            member=administrator, organization=self.organization, is_org_admin=True
        )
        self.drive = Drive.objects.create(
            name="Drive", slug="drive", state="NY", organization=self.organization
        )

    def get_drive(self, slug="drive"):
        return self.client.get(f"/api/drives/{slug}/")

    def test_returns_only_what_the_public_page_shows(self):
        payload = self.get_drive().json()
        self.assertEqual(
            set(payload),
            {
                "id",
                "slug",
                "name",
                "description",
                "organization",
                "state_abbreviation",
                "add_community_url",
                "custom_redistricting_info",
                "state_redistricting_info",
            },
        )
        self.assertEqual(
            set(payload["organization"]),
            {"id", "name", "is_verified", "page_url", "logo_url"},
        )
        self.assertEqual(payload["add_community_url"], "/entry/drive/drive/ny")
        self.assertEqual(payload["state_redistricting_info"]["name"], "New York")
        self.assertIsNone(payload["custom_redistricting_info"])

    def test_organizer_wording_is_returned_when_given(self):
        self.drive.opt_redist_title = "About"
        self.drive.opt_redist_info = "Our own words"
        self.drive.save()
        custom_info = self.get_drive().json()["custom_redistricting_info"]
        self.assertEqual(custom_info["redistricting_text"], "Our own words")

    def test_placeholder_description_is_left_out(self):
        self.drive.description = "A mapping drive for communities of interest"
        self.drive.save()
        self.assertEqual(self.get_drive().json()["description"], "")

    def test_private_drive_page_is_open_to_anyone_with_the_slug(self):
        self.drive.private = True
        self.drive.save()
        self.assertEqual(self.get_drive().status_code, 200)

    def test_unknown_drive_is_not_found(self):
        self.assertEqual(self.get_drive("nothing").status_code, 404)
        self.assertEqual(self.client.get("/drive/nothing/").status_code, 404)

    def test_drive_cannot_be_changed(self):
        self.assertIn(self.client.delete("/api/drives/drive/").status_code, (403, 405))
        self.assertTrue(Drive.objects.filter(slug="drive").exists())

    def test_both_page_addresses_point_the_app_at_the_api(self):
        for address in ("/drive/drive/", "/c/drive/"):
            self.assertContains(self.client.get(address), "/api/drives/drive/")
