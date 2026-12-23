from django.core.files.images import get_image_dimensions
from django.urls import reverse
from rest_framework import serializers

from ..choices import STATES, UNITS
from ..models import AllowList, Drive, Membership, Organization

CUSTOM_REDISTRICTING_FIELDS = [
    "opt_redist_title",
    "opt_redist_info",
    "opt_criteria_title",
    "opt_criteria_info",
    "opt_coi_def_title",
    "opt_coi_def_info",
]


def organization_links(organization):
    url_kwargs = organization.get_url_kwargs()
    return {
        "home_url": reverse("main:home_org", kwargs=url_kwargs),
        "edit_url": reverse("main:edit_org", kwargs=url_kwargs),
        "members_url": reverse("main:manage_org", kwargs=url_kwargs),
        "create_drive_url": reverse("main:create_drive", kwargs=url_kwargs),
        "map_url": reverse("main:partner_map", kwargs={"slug": organization.slug}),
        "api_url": reverse("main:api_managed_organization", args=[organization.pk]),
    }


def drive_links(drive):
    url_kwargs = {**drive.organization.get_url_kwargs(), "cam_pk": drive.pk}
    return {
        "manage_url": reverse("main:drive_home", kwargs=url_kwargs),
        "edit_url": reverse("main:update_drive", kwargs=url_kwargs),
        "invite_url": reverse("main:manage_allowlist", kwargs=url_kwargs),
        "public_url": reverse("main:drive_page", args=[drive.slug]),
        "map_url": reverse(
            "main:partner_map", kwargs={"slug": drive.organization.slug, "drive": drive.slug}
        ),
        "api_url": reverse("main:api_managed_drive", args=[drive.organization_id, drive.pk]),
    }


class DashboardOrganizationSerializer(serializers.ModelSerializer):
    states = serializers.ListField(
        child=serializers.ChoiceField(choices=STATES), allow_empty=False
    )

    class Meta:
        model = Organization
        fields = ["id", "name", "description", "ext_link", "states", "government", "logo", "verified"]
        read_only_fields = ["verified"]

    def get_fields(self):
        fields = super().get_fields()
        # only chosen when the organization is created
        if self.instance is not None:
            for name in ["states", "government"]:
                fields[name].read_only = True
                fields[name].required = False
        return fields

    def validate_logo(self, logo):
        if logo:
            width, height = get_image_dimensions(logo)
            if not 0.5 <= width / height <= 2:
                raise serializers.ValidationError(
                    "Unacceptable image shape. Image should have similar width and height."
                )
        return logo

    def to_representation(self, organization):
        return {
            **super().to_representation(organization),
            **organization_links(organization),
            "logo": organization.logo.url if organization.logo else None,
            "drives": [
                {"id": str(drive.id), "name": drive.name, **drive_links(drive)}
                for drive in Drive.objects.filter(organization=organization)
            ],
            "unit_choices": [{"value": value, "title": str(title)} for value, title in UNITS],
            "is_email_verified": self.context["request"]
            .user.emailaddress_set.filter(verified=True)
            .exists(),
        }


class DashboardDriveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Drive
        fields = [
            "id",
            "name",
            "state",
            "require_user_addresses",
            "description",
            "units",
            "private",
            *CUSTOM_REDISTRICTING_FIELDS,
        ]
        read_only_fields = ["private"]

    def validate(self, attributes):
        custom_texts = [
            attributes.get(name, getattr(self.instance, name, ""))
            for name in CUSTOM_REDISTRICTING_FIELDS
        ]
        if any(custom_texts) and not all(custom_texts):
            raise serializers.ValidationError(
                {"opt_redist_title": "You must fill out none or all of the customized criteria."}
            )
        return attributes

    def to_representation(self, drive):
        organization = drive.organization
        return {
            **super().to_representation(drive),
            **drive_links(drive),
            "organization": {
                "name": organization.name,
                "states": organization.states,
                "government": organization.government,
                **organization_links(organization),
            },
            "unit_choices": [{"value": value, "title": str(title)} for value, title in UNITS],
        }


class MemberSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="member.username")

    class Meta:
        model = Membership
        fields = ["id", "username", "is_org_admin", "date_joined"]


class AddMemberSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=200)


class AllowListEntrySerializer(serializers.ModelSerializer):
    email = serializers.EmailField(max_length=128)

    class Meta:
        model = AllowList
        fields = ["id", "email"]


class AllowListUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
