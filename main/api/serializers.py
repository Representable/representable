"""
What the API returns. Every field is listed by hand, because anything serialized
here is readable by whoever can call the endpoint.
"""
from django.urls import reverse
from rest_framework import serializers

from ..models import Drive, Organization, State

# saved on drives whose organizer did not write a description
PLACEHOLDER_DRIVE_DESCRIPTION = "A mapping drive for communities of interest"


class DriveOrganizationSerializer(serializers.ModelSerializer):
    is_verified = serializers.BooleanField(source="verified")
    page_url = serializers.SerializerMethodField()
    logo_url = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = ["id", "name", "is_verified", "page_url", "logo_url"]

    def get_page_url(self, organization):
        return reverse("main:partner_page", args=[organization.slug])

    def get_logo_url(self, organization):
        return organization.logo.url if organization.logo else None


class OrganizationSerializer(DriveOrganizationSerializer):
    """An organization's public profile."""

    map_url = serializers.SerializerMethodField()

    class Meta:
        model = Organization
        fields = DriveOrganizationSerializer.Meta.fields + [
            "description",
            "states",
            "ext_link",
            "map_url",
        ]

    def get_map_url(self, organization):
        return reverse("main:partner_map", args=[organization.slug])


class StateRedistrictingSerializer(serializers.ModelSerializer):
    """The content_* fields are rich text written by site staff in the admin."""

    abbreviation = serializers.CharField(source="abbr")
    map_url = serializers.SerializerMethodField()

    class Meta:
        model = State
        fields = [
            "name",
            "abbreviation",
            "map_url",
            "content_news",
            "content_criteria",
            "content_coi",
        ]

    def get_map_url(self, state):
        return reverse("main:map", args=[state.abbr])


class DrivePageSerializer(serializers.ModelSerializer):
    description = serializers.SerializerMethodField()
    organization = DriveOrganizationSerializer()
    state_abbreviation = serializers.CharField(source="state")
    add_community_url = serializers.SerializerMethodField()
    custom_redistricting_info = serializers.SerializerMethodField()
    state_redistricting_info = serializers.SerializerMethodField()

    class Meta:
        model = Drive
        fields = [
            "id",
            "slug",
            "name",
            "description",
            "organization",
            "state_abbreviation",
            "add_community_url",
            "custom_redistricting_info",
            "state_redistricting_info",
        ]

    def get_description(self, drive):
        if drive.description == PLACEHOLDER_DRIVE_DESCRIPTION:
            return ""
        return drive.description

    def get_add_community_url(self, drive):
        return reverse("main:entry", kwargs={"drive": drive.slug}) + drive.state.lower()

    def get_custom_redistricting_info(self, drive):
        """The organizer's own wording, which replaces the state's. Plain text."""
        if not drive.opt_redist_title:
            return None
        return {
            "redistricting_title": drive.opt_redist_title,
            "redistricting_text": drive.opt_redist_info,
            "criteria_title": drive.opt_criteria_title,
            "criteria_text": drive.opt_criteria_info,
            "communities_of_interest_text": drive.opt_coi_def_info,
        }

    def get_state_redistricting_info(self, drive):
        state = State.objects.filter(abbr=drive.state).first()
        return StateRedistrictingSerializer(state).data if state else None
