"""What the entry form needs to start, and receiving what it submits."""

import json
import os

from django.conf import settings
from django.contrib.gis.gdal import GDALException
from django.contrib.gis.geos import GEOSException, GEOSGeometry
from django.shortcuts import get_object_or_404
from django.urls import reverse
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from taggit.models import Tag

from ..entry_submission import (
    STATES_USING_2010_CENSUS_UNITS,
    can_submit_to,
    is_recaptcha_solved,
    save_community_entry,
)
from ..forms import AddressForm, CommunityForm
from ..models import BlockGroup, CensusBlock, CommunityEntry, Drive, State
from ..views.main import make_geojson_for_s3

POPULAR_TAG_COUNT = 15


class EntryApiView(APIView):
    def get_state_and_drive(self):
        state = get_object_or_404(State, abbr=self.kwargs["abbreviation"].upper())
        drive = None
        if "drive_slug" in self.kwargs:
            drive = get_object_or_404(Drive, slug=self.kwargs["drive_slug"], state=state.abbr)
            if not can_submit_to(self.request.user, drive):
                raise PermissionDenied("This drive only takes communities from people it invited.")
        return state, drive

    def get(self, request, **kwargs):
        state, drive = self.get_state_and_drive()
        return Response(
            {
                "submit_url": request.path,
                "state": {"abbreviation": state.abbr.lower(), "name": state.name},
                "drive": drive and describe_drive(drive),
                "tags": sorted(Tag.objects.values_list("name", flat=True), key=str.lower),
                "popular_tags": [tag.name for tag in CommunityEntry.tags.most_common()[:POPULAR_TAG_COUNT]],
                "mapbox_key": os.environ.get("DISTR_MAPBOX_KEY"),
                "mapbox_user_name": os.environ.get("MAPBOX_USER_NAME"),
                "recaptcha_site_key": settings.RECAPTCHA_PUBLIC if settings.CHECK_CAPTCHA_SUBMIT else None,
            }
        )

    def post(self, request, **kwargs):
        state, drive = self.get_state_and_drive()
        submitted = request.data

        census_block_ids = submitted.get("census_blocks") or []
        block_group_ids = submitted.get("block_groups") or []
        if not (census_block_ids or block_group_ids):
            return refuse("census_blocks_polygon", "Draw your community on the map.")
        if not submitted.get("census_blocks_polygon"):
            return refuse("census_blocks_polygon", "Draw your community on the map.")

        form_data = {
            name: submitted.get(name, "")
            for name in [
                "entry_name",
                "user_name",
                "cultural_interests",
                "economic_interests",
                "comm_activities",
                "other_considerations",
                "custom_response",
                "population",
            ]
        }
        # parsed here: given text, the form field would read it as web-map metres
        try:
            form_data["census_blocks_polygon"] = GEOSGeometry(
                json.dumps(submitted["census_blocks_polygon"]), srid=4326
            )
        except (GDALException, GEOSException, ValueError):
            return refuse("census_blocks_polygon", "Draw your community on the map.")
        # the trailing comma stops a single tag of several words being split apart
        form_data["tags"] = "".join(f"{name}," for name in submitted.get("tags") or [])

        community_form = CommunityForm(form_data)
        if not community_form.is_valid():
            return Response(community_form.errors, status=status.HTTP_400_BAD_REQUEST)
        if not is_recaptcha_solved(submitted.get("recaptcha_response")):
            return refuse("recaptcha_response", "Invalid reCAPTCHA. Please try again.")

        # census units are created the first time a community uses them
        census_year = 2010 if state.abbr.lower() in STATES_USING_2010_CENSUS_UNITS else 2020
        if census_block_ids:
            unit_field, unit_model, census_ids = "census_blocks", CensusBlock, census_block_ids
        else:
            unit_field, unit_model, census_ids = "block_groups", BlockGroup, block_group_ids
        community_form.cleaned_data[unit_field] = [
            unit_model.objects.get_or_create(census_id=census_id, year=census_year)[0]
            for census_id in census_ids
        ]

        community_entry = save_community_entry(
            user=request.user,
            state=state,
            drive=drive,
            community_form=community_form,
            address_form=AddressForm(submitted.get("address") or {}),
            make_feature=make_geojson_for_s3,
        )
        return Response(
            {"submission_url": submission_url(community_entry)}, status=status.HTTP_201_CREATED
        )


def refuse(field_name, message):
    return Response({field_name: [message]}, status=status.HTTP_400_BAD_REQUEST)


def describe_drive(drive):
    return {
        "id": str(drive.id),
        "name": drive.name,
        "organization_id": drive.organization_id,
        "organization_name": drive.organization.name,
        "custom_question": drive.custom_question,
        "custom_question_example": drive.custom_question_example,
        "draw_layer": drive.draw_layer,
        # anything but census blocks means block groups, including the model's default
        "units": "B" if drive.units == "B" else "BG",
        "require_user_addresses": bool(drive.require_user_addresses),
        "start_longitude": drive.flytox,
        "start_latitude": drive.flytoy,
    }


def submission_url(community_entry):
    map_id = str(community_entry.entry_ID)
    if community_entry.drive:
        return reverse(
            "main:submission_thanks",
            kwargs={
                "map_id": map_id,
                "slug": community_entry.organization.slug,
                "drive": community_entry.drive.slug,
            },
        )
    return reverse(
        "main:submission_thanks", kwargs={"map_id": map_id, "abbr": community_entry.state}
    )
