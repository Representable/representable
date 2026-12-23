"""Builds the data the Vue map pages receive through the json_script template filter."""
import json
import os

from django.middleware.csrf import get_token
from django.utils.formats import date_format
from django.utils.timezone import localtime


def community_geometry(community):
    """The community's outline as a GeoJSON geometry, or None if it has none."""
    geometry = community.census_blocks_polygon or community.user_polygon
    return json.loads(geometry.geojson) if geometry else None


def community_summary(community):
    """The publicly listable facts about a community, as shown on the map pages."""
    return {
        "entry_id": community.entry_ID,
        "name": community.entry_name,
        "submission_url": f"/submission/{community.entry_ID}",
        "organization_name": community.organization.name if community.organization else "",
        "drive_name": community.drive.name if community.drive else "",
        "cultural_interests": community.cultural_interests,
        "comm_activities": community.comm_activities,
        "economic_interests": community.economic_interests,
        "other_considerations": community.other_considerations,
        "geometry": community_geometry(community),
    }


def listed_community(community):
    """A community as it appears in the searchable list beside a map."""
    return {
        **community_summary(community),
        "created_date": date_format(localtime(community.created_at), "DATE_FORMAT"),
        "population": community.population,
        "tags": [tag.name for tag in community.tags.all()],
        "census_block_count": len(community.census_blocks.all()),
        "block_group_count": len(community.block_groups.all()),
    }


def map_settings(request):
    return {
        "mapbox_access_token": os.environ.get("DISTR_MAPBOX_KEY"),
        "mapbox_account_name": os.environ.get("MAPBOX_USER_NAME"),
        "csrf_token": get_token(request),
    }
