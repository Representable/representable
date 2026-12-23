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
import boto3
import zipfile
from django.contrib import messages
from django.http import (
    HttpResponse,
    HttpResponseNotFound,
    HttpResponseRedirect,
    JsonResponse,
    Http404,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import (
    TemplateView,
    ListView,
    CreateView,
    UpdateView,
    DetailView,
)
from django.views import View
from ..community_map_data import (
    community_geometry,
)
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    UserPassesTestMixin,
    AccessMixin,
)
from django.contrib.auth.views import redirect_to_login
from allauth.account.models import (
    EmailConfirmation,
    EmailAddress,
    EmailConfirmationHMAC,
)

from django.forms import formset_factory
from ..emails import primary_email_address
from ..visibility import can_open, listable_by
from ..entry_submission import can_submit_to
from ..models import (
    CommunityEntry,
    AllowList,
    Membership,
    Organization,
    Address,
    DriveToken,
    Drive,
    State,
    Signature,
    BlockGroup,
    CensusBlock,
    Report,
)
from ..admin import (
    ReportAdmin,
)
from django.utils.html import format_html
from ..choices import STATES
from django.views.generic.edit import FormView
from django.core.serializers import serialize
from django.utils.translation import gettext as _
from django.utils.translation import (
    activate,
    get_language,
)
from django.urls import reverse, reverse_lazy
from representable.settings.base import STATIC_ROOT

# from django.utils.translation import (
#     LANGUAGE_SESSION_KEY,
#     check_for_language,
#     get_language,
#     to_locale,
# )
from shapely.geometry import mapping
from geojson_rewind import rewind
import geojson
import os
import json
import re
import csv
import hmac
import hashlib
import base64
from django.template import loader
import shapely.wkt
from taggit.models import Tag
from django.contrib.auth.models import Group
from itertools import islice
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
import pandas as pd
import requests

from django.conf import settings
from django.utils.http import urlencode

from .vue_page import MAP_LOOKUP_SCRIPTS, VuePageView, render_vue_page
from ..api.map_pages import parse_map_center


# ******************************************************************************#

# must be imported after other models
from django.contrib.gis.geos import Point, Polygon, MultiPolygon
from django.contrib.gis.db.models import Union
from django.contrib.gis.geos import GEOSGeometry


# ******************************************************************************#

from googleapiclient import discovery

def block_group_polygons(request, abbr):
    try:
        s3_resource = boto3.resource('s3')
        s3_object = s3_resource.Object('dev-precomputed-blockgroups', 'adj-n-bounds-'+abbr+'.json')
        return JsonResponse(json.loads(s3_object.get()['Body'].read()))
    except Exception as e:
        raise Http404

# custom mixin redirects to signup page/tab rather than login
class SignupRequiredMixin(AccessMixin):
    """Verify that the current user is authenticated."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(
                request.get_full_path(),
                "/accounts/signup/",
                self.get_redirect_field_name(),
            )
        return super().dispatch(request, *args, **kwargs)


"""
Documentation: https://docs.djangoproject.com/en/2.1/topics/class-based-views/
"""


class Index(VuePageView):
    page_component = "HomePage"


# ******************************************************************************#


class About(VuePageView):
    page_component = "AboutPage"


# ******************************************************************************#


class FAQ(VuePageView):
    page_component = "FaqPage"


# ******************************************************************************#


class Glossary(VuePageView):
    page_component = "GlossaryPage"


# ******************************************************************************#


class Resources(View):
    def get(self, request, abbr=None, state=""):
        page_data = {}
        if abbr:
            if not State.objects.filter(abbr=abbr.upper()).exists():
                return redirect("main:resources")
            page_data = {"api_url": reverse("main:api_state", args=[abbr])}
        return render_vue_page(
            request,
            "ResourcesPage",
            page_data=page_data,
            classic_scripts=MAP_LOOKUP_SCRIPTS[:1],
        )


# ******************************************************************************#


class Privacy(VuePageView):
    page_component = "PrivacyPage"


# ******************************************************************************#


class Terms(VuePageView):
    page_component = "TermsPage"


# ******************************************************************************#


# class Blog(TemplateView):
#     template_name = "main/pages/blog.html"


# ******************************************************************************#


# class EntryPreview(TemplateView):
#     template_name = "main/entry_preview.html"


class StateSelection(VuePageView):
    page_component = "StateSelectionPage"
    classic_scripts = MAP_LOOKUP_SCRIPTS[:1]


# ******************************************************************************#


class StatePage(View):
    def get(self, request, abbr):
        if not State.objects.filter(abbr=abbr.upper()).exists():
            return redirect("main:entry", abbr=abbr)
        return render_vue_page(
            request, "StatePage", page_data={"api_url": reverse("main:api_state", args=[abbr])}
        )


# ******************************************************************************#
class Review(LoginRequiredMixin, View):
    """The signed-in user's own communities, each of which they can delete."""

    def get(self, request):
        return render_vue_page(
            request,
            "MyCommunitiesPage",
            is_text_page=False,
            page_data={"api_url": reverse("main:api_my_communities")},
            title=_("Review Communities"),
            is_search_indexed=False,
        )


class Submission(View):
    """One community's page. SubmissionPage.vue fetches it from the API."""

    def get(self, request, map_id, abbr=None, slug="", drive=""):
        community = get_object_or_404(CommunityEntry, entry_ID=map_id)
        if not can_open(request.user, community) or community_geometry(community) is None:
            raise Http404

        is_thanks = "thanks" in request.path
        if is_thanks and request.user.is_authenticated:
            if not EmailAddress.objects.filter(user=request.user, verified=True).exists():
                EmailConfirmationHMAC(
                    email_address=primary_email_address(request.user)
                ).send(request, False)

        query = {}
        if abbr:
            query["abbr"] = abbr
        if is_thanks:
            query["thanks"] = "1"
        api_url = reverse("main:api_submission", args=[community.entry_ID])
        return render_vue_page(
            request,
            "SubmissionPage",
            is_text_page=False,
            page_data={"api_url": f"{api_url}?{urlencode(query)}"},
            title=community.entry_name,
            classic_scripts=MAP_LOOKUP_SCRIPTS,
        )


def make_geojson(request, community_entry):
    serialized_geojson = serialize(
        "geojson",
        [community_entry],
        geometry_field="census_blocks_polygon",
        fields=(
            "entry_name",
            "entry_ID",
            "cultural_interests",
            "economic_interests",
            "comm_activities",
            "other_considerations",
            "custom_response",
            "population",
        ),
    )
    geojson_collection = geojson.loads(serialized_geojson)
    geojson_collection = rewind(geojson_collection)
    geojson_collection.pop("crs", None)
    # iterate over block_groups or census_blocks in order to get array of IDs
    if community_entry.block_groups.exists():
        geojson_collection["features"][0]["properties"]["block_group_ids"] = [
            block_group.census_id for block_group in community_entry.block_groups.all()
        ]
    elif community_entry.census_blocks.exists():
        geojson_collection["features"][0]["properties"]["census_block_ids"] = [
            census_block.census_id for census_block in community_entry.census_blocks.all()
        ]
    # include organization and drive submitted to, if so
    if community_entry.organization:
        geojson_collection["features"][0]["properties"][
            "organization"
        ] = community_entry.organization.name
    if community_entry.drive:
        geojson_collection["features"][0]["properties"]["drive"] = community_entry.drive.name
    # include address if user is authenticated + either author or org admin
    if request.user.is_authenticated:
        is_organization_admin = community_entry.organization and (
            request.user.is_org_admin(community_entry.organization_id)
        )
        if is_organization_admin or request.user == community_entry.user:
            geojson_collection["features"][0]["properties"]["author_name"] = community_entry.user_name
            for address in Address.objects.filter(entry=community_entry):
                full_address = (
                    address.street + " " + address.city + ", " + address.state + " " + address.zipcode
                )
                geojson_collection["features"][0]["properties"]["address"] = full_address
    community_feature = geojson_collection["features"][0]
    return community_feature


# make geojson for state map pages
def make_geojson_for_state_map_page(request, community_entry):
    serialized_geojson = serialize(
        "geojson",
        [community_entry],
        geometry_field="census_blocks_polygon",
        fields=(
            "entry_name",
            "entry_ID",
            "cultural_interests",
            "economic_interests",
            "comm_activities",
            "other_considerations",
            "custom_response",
            "population",
        ),
    )
    geojson_collection = geojson.loads(serialized_geojson)
    geojson_collection = rewind(geojson_collection)
    geojson_collection.pop("crs", None)
    # iterate over block_groups or census_blocks in order to get array of IDs
    if community_entry.block_groups.exists():
        geojson_collection["features"][0]["properties"]["block_group_ids"] = [
            block_group.census_id for block_group in community_entry.block_groups.all()
        ]
    elif community_entry.census_blocks.exists():
        geojson_collection["features"][0]["properties"]["census_block_ids"] = [
            census_block.census_id for census_block in community_entry.census_blocks.all()
        ]
    # include address if user is authenticated + either author or org admin
    if request.user.is_authenticated:
        is_organization_admin = community_entry.organization and (
            request.user.is_org_admin(community_entry.organization_id)
        )
        if is_organization_admin or request.user == community_entry.user:
            geojson_collection["features"][0]["properties"]["author_name"] = community_entry.user_name
            for address in Address.objects.filter(entry=community_entry):
                full_address = (
                    address.street + " " + address.city + ", " + address.state + " " + address.zipcode
                )
                geojson_collection["features"][0]["properties"]["address"] = full_address
        else:
            geojson_collection["features"][0]["properties"]["author_name"] = ""
            geojson_collection["features"][0]["properties"]["address"] = ""
    # include organization and drive submitted to, if so
    if community_entry.organization:
        geojson_collection["features"][0]["properties"][
            "organization"
        ] = community_entry.organization.name
    if community_entry.drive:
        geojson_collection["features"][0]["properties"]["drive"] = community_entry.drive.name

    community_feature = geojson_collection["features"][0]
    return community_feature


# ******************************************************************************#


def excel_text(census_ids):
    """CSV cells that Excel shows as text, not as 9.9E+14 or without leading zeros."""
    return ['="%s"' % census_id for census_id in census_ids]


class ExportView(TemplateView):
    template = "main/export.html"

    def get(self, request, *args, **kwargs):
        community_entry = get_object_or_404(
            CommunityEntry, entry_ID=request.GET.get("map_id")
        )
        if not can_open(request.user, community_entry):
            raise Http404

        if "abbr" in self.kwargs:
            folder_name = self.kwargs["abbr"]
        else:
            if community_entry.drive:
                folder_name = community_entry.drive.slug
            else:
                folder_name = community_entry.state

        community_feature = make_geojson(request, community_entry)

        export_name = community_entry.entry_name.replace(" ", "_")
        if "csv" in request.path:
            # this is the new code -- turns geojson into csv for export
            testimony_properties = dict(community_feature['properties'])
            # a community is drawn from block groups or census blocks (or neither)
            block_groups = testimony_properties.pop('block_group_ids', [])
            census_blocks = testimony_properties.pop('census_block_ids', [])
            block_ids = block_groups or census_blocks
            block_assignment_csv = pd.DataFrame(
                {'BLOCKID': excel_text(block_ids), 'DISTRICT': [1] * len(block_ids)}
            ).to_csv(index=False)
            # get the testimony for the second csv file
            testimony_csv = pd.Series(testimony_properties).to_csv()
            response = HttpResponse(content_type='application/zip')
            with zipfile.ZipFile(response, "w") as zip_archive:
                zip_archive.writestr('%s.csv' % export_name, block_assignment_csv)
                zip_archive.writestr('%s_testimony.csv' % export_name, testimony_csv)
                zip_archive.write(STATIC_ROOT + '/main/readme/README_csv.txt', arcname="README_csv.txt")
            response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name
        else:
            # create a zip file that includes geojson + readme explaining the file format and including questions from survey page
            response = HttpResponse(content_type='application/zip')
            with zipfile.ZipFile(response, "w") as zip_archive:
                with zip_archive.open("%s.geojson" % export_name, "w") as geojson_file:
                    geojson_file.write(geojson.dumps(community_feature).encode("utf-8"))
                zip_archive.write(STATIC_ROOT + '/main/readme/README_geojson.txt', arcname="README_geojson.txt")
            response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name
        return response


# ******************************************************************************#


class Map(View):
    """Every public community in one state."""

    def get(self, request, state, longitude=None, latitude=None):
        state_record = get_object_or_404(State, abbr=state.upper())
        query = {}
        if longitude is not None:
            center = parse_map_center(longitude, latitude)
            if not center:
                return redirect("main:map", state=state)
            query = {"longitude": center[0], "latitude": center[1]}
        api_url = reverse("main:api_state_map", args=[state])
        return render_vue_page(
            request,
            "CommunityMapPage",
            is_text_page=False,
            page_data={"api_url": f"{api_url}?{urlencode(query)}"},
            title=f"{state_record.name} {_('State Map')}",
            classic_scripts=MAP_LOOKUP_SCRIPTS,
            is_search_indexed=False,
        )


# ******************************************************************************#


def s3_geojson_export(s3_response, community_entry, request):
    response_text = s3_response["Body"].read().decode("utf-8")
    parsed_geojson = geojson.loads(response_text)
    community_geojson = rewind(parsed_geojson)
    if request.user.is_authenticated:
        is_organization_admin = community_entry.organization and (
            request.user.is_org_admin(community_entry.organization_id)
        )
        if is_organization_admin or request.user == community_entry.user:
            community_geojson["properties"]["author_name"] = community_entry.user_name
            for address in Address.objects.filter(entry=community_entry):
                full_address = (
                    address.street + " " + address.city + ", " + address.state + " " + address.zipcode
                )
                community_geojson["properties"]["address"] = full_address
    return community_geojson


def make_geojson_for_s3(community_entry):
    serialized_geojson = serialize(
        "geojson",
        [community_entry],
        geometry_field="census_blocks_polygon",
        fields=(
            "entry_name",
            "entry_ID",
            "cultural_interests",
            "economic_interests",
            "comm_activities",
            "other_considerations",
            "custom_response",
            "population",
        ),
    )
    geojson_collection = geojson.loads(serialized_geojson)
    geojson_collection = rewind(geojson_collection)
    geojson_collection.pop("crs", None)
    # # iterate over block_groups or census_blocks in order to get array of IDs
    # if user_map.block_groups.exists():
    #     gj["features"][0]["properties"]["block_group_ids"] = [bg.census_id for bg in user_map.block_groups.all()]
    # elif user_map.census_blocks.exists():
    #     gj["features"][0]["properties"]["census_block_ids"] = [block.census_id for block in user_map.census_blocks.all()]
    # # include organization and drive submitted to, if so
    if community_entry.organization:
        geojson_collection["features"][0]["properties"][
            "organization"
        ] = community_entry.organization.name
    else:
        geojson_collection["features"][0]["properties"]["organization"] = ""
    if community_entry.drive:
        geojson_collection["features"][0]["properties"]["drive"] = community_entry.drive.name
    else:
        geojson_collection["features"][0]["properties"]["drive"] = ""
    if community_entry.state:
        geojson_collection["features"][0]["properties"]["state"] = community_entry.state
    else:
        geojson_collection["features"][0]["properties"]["state"] = ""
    community_feature = geojson_collection["features"][0]
    return community_feature


class EntryView(LoginRequiredMixin, View):
    """The form that adds a community. It reads and submits through main/api/entry.py."""

    def get(self, request, abbr=None, drive="", **kwargs):
        if not abbr:
            return redirect("/#select")
        if abbr.upper() not in dict(STATES):
            return redirect("/state_selection")
        api_url = reverse("main:api_entry", args=[abbr])
        if drive:
            mapping_drive = get_object_or_404(Drive, slug=drive)
            if abbr.upper() != mapping_drive.state:
                return redirect(
                    "/entry/drive/" + mapping_drive.slug + "/" + mapping_drive.state.lower()
                )
            if not can_submit_to(request.user, mapping_drive):
                # if someone somehow gets the URL for a private drive
                return redirect("main:entry")
            api_url = reverse("main:api_drive_entry", args=[abbr, drive])
        return render_vue_page(
            request,
            "EntryPage",
            page_data={"api_url": api_url},
            title="Add your community",
            classic_scripts=MAP_LOOKUP_SCRIPTS[:1],
            is_search_indexed=False,
            page_type="entry",
            is_text_page=False,
        )


# ******************************************************************************#


class MultiExportView(TemplateView):
    template = "main/export.html"

    def post(self, request, *args, **kwargs):
        if not self.request.user.is_authenticated:
            return HttpResponseRedirect(
                "%s?next=%s" % (settings.LOGIN_URL, request.path)
            )
        state_abbreviation = self.kwargs["abbr"]
        requested_entry_ids = set(json.loads(request.POST["cois"]))
        state = State.objects.get(abbr=state_abbreviation.upper())

        submissions = state.submissions.all()
        if "all" not in requested_entry_ids:
            submissions = submissions.filter(entry_ID__in=requested_entry_ids)
        community_entries = (
            listable_by(request.user, submissions)
            .defer("census_blocks_polygon_array", "user_polygon")
            .prefetch_related("organization", "drive")
        )

        if not community_entries:
            # TODO: if the query is empty, return something more appropriate
            # than an empty geojson? - jf

            return HttpResponse(
                geojson.dumps({}), content_type="application/json"
            )

        community_features = [
            make_geojson_for_state_map_page(request, community_entry)
            for community_entry in community_entries
        ]

        feature_collection = geojson.FeatureCollection(community_features)
        export_name = state.name.replace(" ", "_") + "_communities"

        if kwargs["type"] == "geo":
            print("********", "geo", "********")
            response = HttpResponse(
                geojson.dumps(feature_collection), content_type="application/json"
            )
            # create a zip file that includes geojson + readme explaining the file format and including questions from survey page
            # with zipfile.ZipFile(response, "w") as z:
            #     with z.open("%s.geojson" % export_name, "w") as c:
            #         c.write(geojson.dumps(final).encode("utf-8"))
            #     z.write(STATIC_ROOT + '/main/readme/README_geojson.txt', arcname="README_geojson.txt")
            # response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name
        else:
            print('********', 'csv', '********')
            community_frames = []
            testimony_property_names = ["entry_name", "author_name", "address", "cultural_interests", "economic_interests", "comm_activities", "other_considerations", "custom_response"]
            for feature_index, community_feature in enumerate(community_features):
                community_columns = dict()
                # TODO: get population for each individual block group / block
                if 'block_group_ids' in community_feature['properties']:
                    community_columns['BLOCKID'] = community_feature['properties']['block_group_ids']
                elif 'census_block_ids' in community_feature['properties']:
                    community_columns['BLOCKID'] = community_feature['properties']['census_block_ids']
                else:
                    continue
                community_columns['BLOCKID'] = excel_text(community_columns['BLOCKID'])
                community_columns['DISTRICT'] = [feature_index + 1] * len(community_columns['BLOCKID'])
                for property_name in testimony_property_names:
                    community_columns[property_name] = [community_feature['properties'][property_name]] * len(community_columns['BLOCKID'])

                # include organization and drive submitted to, if so
                organization_name = community_feature['properties'].get('organization', '')
                drive_name = community_feature['properties'].get('drive', '')
                community_columns['organization'] = [organization_name] * len(community_columns['BLOCKID'])
                community_columns['drive'] = [drive_name] * len(community_columns['BLOCKID'])

                community_frames.append(pd.DataFrame(community_columns))

            combined_dataframe = pd.concat(community_frames) if community_frames else pd.DataFrame()
            response = HttpResponse(combined_dataframe.to_csv(index=False), content_type="text/csv")
            # response = HttpResponse(content_type='application/zip')
            # with zipfile.ZipFile(response, "w") as z:
            #     z.writestr('%s.csv' % export_name, comm_csv)
            #     z.write(STATIC_ROOT + '/main/readme/README_csv.txt', arcname="README_csv.txt")
            # response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name
        return response
