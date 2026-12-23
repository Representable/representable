"""The data behind the pages that draw communities on a map."""
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.templatetags.static import static
from django.urls import reverse
from django.utils.translation import gettext as _
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from ..community_map_data import (
    community_geometry,
    community_summary,
    listed_community,
    map_settings,
)
from ..models import Address, CommunityEntry, Drive, Organization, State
from ..visibility import can_open, listable_by

# west, east, south, north: the most extreme points of the United States
UNITED_STATES_BOUNDS = (-171.791110603, -66.96466, 18.91619, 71.3577635769)


def parse_map_center(longitude, latitude):
    """The center as two numbers, or None if they are not a place in the US."""
    try:
        longitude, latitude = float(longitude), float(latitude)
    except ValueError:
        return None
    west, east, south, north = UNITED_STATES_BOUNDS
    if west <= longitude <= east and south <= latitude <= north:
        return longitude, latitude
    return None


class StateMapApiView(APIView):
    """Every public community in one state."""

    permission_classes = [AllowAny]

    def get(self, request, state):
        state_abbreviation = state.lower()
        state_record = get_object_or_404(State, abbr=state_abbreviation.upper())
        # communities that fail the profanity check are not admin_approved
        public_communities = (
            state_record.submissions.filter(private=False, admin_approved=True)
            .defer("census_blocks_polygon_array")
            .select_related("organization", "drive")
            .prefetch_related("tags", "census_blocks", "block_groups")
            .order_by("-created_at")
        )
        communities = [listed_community(community) for community in public_communities]
        center = parse_map_center(
            request.query_params.get("longitude", ""),
            request.query_params.get("latitude", ""),
        )
        return Response(
            {
                **map_settings(request),
                "title": f"{state_record.name} {_('State Map')}",
                "communities": [c for c in communities if c["geometry"]],
                "state_abbreviation": state_abbreviation,
                "center_longitude": center[0] if center else None,
                "center_latitude": center[1] if center else None,
                "is_signed_in": request.user.is_authenticated,
                "login_url": f"{reverse('account_login')}?next=/map/{state}/",
                "multi_export_link": f"/multiexport/{state_abbreviation}",
                "export_uses_selection": True,
                "export_file_name": f"{state_record.name.replace(' ', '_')}_communities",
            }
        )


class PartnerMapApiView(APIView):
    """The communities submitted to one organization, or to one of its drives."""

    permission_classes = [AllowAny]

    def get(self, request, slug, drive_slug=""):
        organization = get_object_or_404(Organization, slug=slug)
        drive = (
            get_object_or_404(Drive, slug=drive_slug, organization=organization)
            if drive_slug
            else None
        )
        user = request.user
        is_organization_admin = user.is_authenticated and user.is_org_admin(organization.id)

        submissions = (drive or organization).submissions.all()
        if not is_organization_admin:
            submissions = listable_by(user, submissions.filter(admin_approved=True))
        submissions = (
            submissions.defer("census_blocks_polygon_array")
            .select_related("organization", "drive", "user")
            .prefetch_related("tags", "census_blocks", "block_groups")
            .order_by("-created_at")
        )

        communities = []
        for submission in submissions:
            community = listed_community(submission)
            if not community["geometry"]:
                continue
            community.update(
                report_id=submission.id,
                # only shown in the list when the page is not already about one drive
                drive_name="" if drive else community["drive_name"],
                organization_name="",
                is_hidden=not submission.admin_approved,
                is_private=submission.private,
                author_name=(submission.user_name or submission.user.username)
                if is_organization_admin
                else "",
            )
            communities.append(community)

        page_path = f"/map/p/{slug}/{drive_slug}/" if drive else f"/map/p/{slug}/"
        export_scope = f"drive/{drive.slug}" if drive else f"org/{organization.slug}"
        return Response(
            {
                **map_settings(request),
                "title": organization.name,
                "drive_name": drive.name if drive else "",
                "verified_badge_url": static("img/verified.svg") if organization.verified else "",
                "communities": communities,
                "state_abbreviation": (drive.state if drive else organization.states[0]).lower(),
                "center_longitude": None,
                "center_latitude": None,
                "is_signed_in": user.is_authenticated,
                "login_url": f"{reverse('account_login')}?next={page_path}",
                "multi_export_link": f"/multiexport/{export_scope}",
                "export_uses_selection": False,
                "report": {
                    "organization_slug": organization.slug,
                    "drive_slug": drive_slug,
                    "hides_community": is_organization_admin,
                    "reporter_email": user.email if user.is_authenticated else "",
                },
            }
        )


class MyCommunitiesApiView(APIView):
    """The signed-in user's own communities."""

    def get(self, request):
        own_communities = CommunityEntry.objects.filter(user=request.user).select_related(
            "organization", "drive"
        )
        summaries = [community_summary(community) for community in own_communities]
        return Response(
            {
                **map_settings(request),
                "communities": [summary for summary in summaries if summary["geometry"]],
            }
        )


class MyCommunityApiView(APIView):
    def delete(self, request, entry_id):
        # filtering by user is what stops anyone deleting another person's community
        deleted_count, _deleted_by_model = CommunityEntry.objects.filter(
            user=request.user, entry_ID=entry_id
        ).delete()
        if not deleted_count:
            raise Http404
        return Response(status=status.HTTP_204_NO_CONTENT)


def drives_open_to(user, community):
    """
    The drives this community can still be added to: only its author may do that,
    once, and only if they gave an address with it.
    """
    if not (
        user.is_authenticated
        and community.user_id == user.id
        and community.drive_id is None
        and Address.objects.filter(entry=community).exists()
    ):
        return Drive.objects.none()
    return Drive.objects.filter(
        state=community.state.upper(), is_active=True, private=False
    ).select_related("organization")


def openable_community(user, entry_id):
    community = get_object_or_404(CommunityEntry, entry_ID=entry_id)
    if not can_open(user, community):
        raise Http404
    return community


class SubmissionApiView(APIView):
    """One community. A private one is only for its author and organization."""

    permission_classes = [AllowAny]

    def get(self, request, entry_id):
        community = openable_community(request.user, entry_id)
        geometry = community_geometry(community)
        if geometry is None:
            raise Http404
        # an entry outside a drive can have its state named by the page address
        state_abbreviation = community.state
        if not community.drive:
            state_abbreviation = request.query_params.get("abbr", community.state)
        drive = community.drive
        return Response(
            {
                **map_settings(request),
                "entry_id": community.entry_ID,
                "geometry": geometry,
                "population": community.population,
                "state_abbreviation": state_abbreviation.lower(),
                "is_thanks": "thanks" in request.query_params,
                "entry_name": community.entry_name,
                "file_name": community.human_readable_name(),
                "answers": {
                    "comm_activities": community.comm_activities,
                    "cultural_interests": community.cultural_interests,
                    "economic_interests": community.economic_interests,
                    "other_considerations": community.other_considerations,
                },
                "tags": [tag.name for tag in community.tags.all()],
                "drive_name": drive.name if drive else "",
                "organization_name": str(community.organization) if community.organization else "",
                "custom_question": drive.custom_question if drive else "",
                "custom_response": community.custom_response,
                "map_page_url": f"/map/{community.state}",
                "export_path_state": state_abbreviation,
                "drive_choices": [
                    {"value": str(choice.id), "title": f"{choice.name} - {choice.organization}"}
                    for choice in drives_open_to(request.user, community)
                ],
            }
        )


class AddToDriveSerializer(serializers.Serializer):
    drive_id = serializers.UUIDField()


class SubmissionDriveApiView(APIView):
    def post(self, request, entry_id):
        requested = AddToDriveSerializer(data=request.data)
        requested.is_valid(raise_exception=True)
        with transaction.atomic():
            community = openable_community(request.user, entry_id)
            drive = drives_open_to(request.user, community).filter(
                id=requested.validated_data["drive_id"]
            ).first()
            if not drive:
                raise serializers.ValidationError(
                    {"drive_id": "This community cannot be added to that drive."}
                )
            community.drive = drive
            community.organization = drive.organization
            community.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
