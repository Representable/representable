from ..models import (
    User,
    Membership,
    Organization,
    CommunityEntry,
    Drive,
    Address,
    Report,
)

# from django.views.generic.detail import SingleObjectMixin
from django.views.generic import (
    View,
    TemplateView,
    ListView,
    CreateView,
    UpdateView,
    DetailView,
)

# import boto3
# import botocore
import pandas
import zipfile
from representable.settings.base import STATIC_ROOT
from django.contrib.gis import geos
from django.contrib.gis.geos import GEOSGeometry, MultiPolygon, Polygon

# from django.contrib.gis.geos import GEOSGeometry
import geojson
from django.shortcuts import get_object_or_404
from geojson_rewind import rewind
from django.core.serializers import serialize
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.templatetags.static import static
from django.urls import reverse, reverse_lazy

from ..visibility import listable_by

from .main import make_geojson
from .vue_page import MAP_LOOKUP_SCRIPTS, VuePageView, render_vue_page


class IndexView(VuePageView):
    page_component = "PartnerListPage"

    def get_page_data(self):
        return {"api_url": reverse("main:api_organizations")}


class PartnerView(View):
    def get(self, request, slug):
        organization = get_object_or_404(Organization, slug=slug)
        return render_vue_page(
            request,
            "PartnerPage",
            page_data={"api_url": reverse("main:api_organization", args=[organization.slug])},
            title=organization.name,
        )


class WelcomeView(VuePageView):
    page_component = "PartnerWelcomePage"


class PartnerMap(View):
    """The communities submitted to one organization, or to one of its drives."""

    def get(self, request, slug, drive):
        organization = get_object_or_404(Organization, slug=slug)
        if drive:
            get_object_or_404(Drive, slug=drive, organization=organization)
        return render_vue_page(
            request,
            "CommunityMapPage",
            is_text_page=False,
            page_data={
                "api_url": reverse(
                    "main:api_partner_map", args=[slug, drive] if drive else [slug]
                )
            },
            title=organization.name,
            classic_scripts=MAP_LOOKUP_SCRIPTS,
            is_search_indexed=False,
        )


# ******************************************************************************#


class MultiExportView(TemplateView):
    template = "main/export.html"

    def get(self, request, drive=None, org=None, **kwargs):

        if drive:
            community_entries = CommunityEntry.objects.filter(
                drive__slug=drive, admin_approved=True
            )

        if org:
            community_entries = CommunityEntry.objects.filter(
                organization__slug=org, admin_approved=True
            )

        community_entries = listable_by(request.user, community_entries)

        if not community_entries:
            # TODO: if the query is empty, return something more appropriate
            # than an empty geojson? - jf

            return HttpResponse(
                geojson.dumps({}), content_type="application/json"
            )

        community_features = [
            make_geojson(request, community_entry)
            for community_entry in community_entries
            if community_entry.organization
        ]

        feature_collection = geojson.FeatureCollection(community_features)
        # setting name of exported file
        if drive:
            exported_drive = Drive.objects.get(slug=drive)
            export_name = exported_drive.name.replace(" ", "_") + "_communities"
        else:
            exported_organization = Organization.objects.get(slug=org)
            export_name = exported_organization.name.replace(" ", "_") + "_communities"

        if(kwargs['type'] == 'geo'):
            print('********', 'geo', '********')
            # create a zip file that includes geojson + readme explaining the file format and including questions from survey page
            response = HttpResponse(content_type='application/zip')
            with zipfile.ZipFile(response, "w") as zip_archive:
                with zip_archive.open("%s.geojson" % export_name, "w") as geojson_file:
                    geojson_file.write(geojson.dumps(feature_collection).encode("utf-8"))
                zip_archive.write(STATIC_ROOT + '/main/readme/README_geojson.txt', arcname="README_geojson.txt")
            response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name
        else:
            print('********', 'csv', '********')
            community_frames = []
            for feature_index, community_feature in enumerate(community_features):
                community_columns = dict()
                if 'block_group_ids' in community_feature['properties']:
                    community_columns['BLOCKID'] = community_feature['properties']['block_group_ids']
                elif 'census_block_ids' in community_feature['properties']:
                    community_columns['BLOCKID'] = community_feature['properties']['census_block_ids']
                else:
                    continue
                community_columns['DISTRICT'] = [feature_index + 1] * len(community_columns['BLOCKID'])
                community_frames.append(pandas.DataFrame(community_columns))
            combined_dataframe = pandas.concat(community_frames) if community_frames else pandas.DataFrame()
            block_assignment_csv = combined_dataframe.to_csv(index=False)
            response = HttpResponse(content_type='application/zip')
            with zipfile.ZipFile(response, "w") as zip_archive:
                zip_archive.writestr('%s.csv' % export_name, block_assignment_csv)
                zip_archive.write(STATIC_ROOT + '/main/readme/README_csv.txt', arcname="README_csv.txt")
            response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name

        return response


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


# ******************************************************************************#


class ReportView(View):
    def post(self, request, **kwargs):
        community_id = request.POST["cid"]
        email = request.POST["email"]

        org_slug = request.POST["org_slug"].replace("/", "")
        drive_slug = request.POST["drive_slug"].replace("/", "")

        community = CommunityEntry.objects.get(id=community_id)

        report = Report(community=community, email=email)
        report.save()

        # only an admin of the community's organization may hide it
        if request.user.is_authenticated and request.user.is_org_admin(
            community.organization_id
        ):
            report.unapprove()

        return HttpResponseRedirect(
            reverse_lazy(
                "main:partner_map",
                kwargs={"slug": org_slug, "drive": drive_slug},
            )
            + "#reportSubmitted"
        )


# ******************************************************************************#
