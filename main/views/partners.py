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
import json
import geojson
from django.shortcuts import get_object_or_404
from geojson_rewind import rewind
from django.core.serializers import serialize
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.templatetags.static import static
from django.urls import reverse, reverse_lazy

from ..community_map_data import listed_community, map_settings
from ..visibility import listable_by

from .main import make_geojson


class IndexView(ListView):
    model = Organization
    template_name = "main/partners/index.html"
    pk_url_kwarg = "pk"


class PartnerView(DetailView):
    model = Organization
    template_name = "main/partners/page.html"
    pk_url_kwarg = "pk"


class WelcomeView(TemplateView):
    model = Organization
    template_name = "main/partners/get_started.html"
    pk_url_kwarg = "pk"


class PartnerMap(TemplateView):
    """The communities submitted to one organization, or to one of its drives."""

    template_name = "main/partners/map.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        organization = get_object_or_404(Organization, slug=self.kwargs["slug"])
        drive_slug = self.kwargs["drive"]
        drive = (
            get_object_or_404(Drive, slug=drive_slug, organization=organization)
            if drive_slug else None
        )
        user = self.request.user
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
                author_name=(submission.user_name or submission.user.username) if is_organization_admin else "",
            )
            communities.append(community)

        export_scope = f"drive/{drive.slug}" if drive else f"org/{organization.slug}"
        context["page_data"] = {
            **map_settings(self.request),
            "title": organization.name,
            "drive_name": drive.name if drive else "",
            "verified_badge_url": static("img/verified.svg") if organization.verified else "",
            "communities": communities,
            "state_abbreviation": (drive.state if drive else organization.states[0]).lower(),
            "center_longitude": None,
            "center_latitude": None,
            "is_signed_in": user.is_authenticated,
            "login_url": f"{reverse('account_login')}?next={self.request.path}",
            "multi_export_link": f"/multiexport/{export_scope}",
            "export_uses_selection": False,
            "report": {
                "organization_slug": organization.slug,
                "drive_slug": drive_slug,
                "hides_community": is_organization_admin,
                "reporter_email": user.email if user.is_authenticated else "",
            },
        }
        return context


# ******************************************************************************#


class MultiExportView(TemplateView):
    template = "main/export.html"

    def get(self, request, drive=None, org=None, **kwargs):

        if drive:
            query = CommunityEntry.objects.filter(
                drive__slug=drive, admin_approved=True
            )

        if org:
            query = CommunityEntry.objects.filter(
                organization__slug=org, admin_approved=True
            )

        query = listable_by(request.user, query)

        if not query:
            # TODO: if the query is empty, return something more appropriate
            # than an empty geojson? - jf

            return HttpResponse(
                geojson.dumps({}), content_type="application/json"
            )

        all_gj = []
        for entry in query:
            if not entry.organization:
                continue
            gj = make_geojson(request, entry)
            all_gj.append(gj)

        final = geojson.FeatureCollection(all_gj)
        # setting name of exported file
        if drive:
            drive_obj = Drive.objects.get(slug=drive)
            export_name = drive_obj.name.replace(" ", "_") + "_communities"
        else:
            org_obj = Organization.objects.get(slug=org)
            export_name = org_obj.name.replace(" ", "_") + "_communities"

        if(kwargs['type'] == 'geo'):
            print('********', 'geo', '********')
            # create a zip file that includes geojson + readme explaining the file format and including questions from survey page
            response = HttpResponse(content_type='application/zip')
            with zipfile.ZipFile(response, "w") as z:
                with z.open("%s.geojson" % export_name, "w") as c:
                    c.write(geojson.dumps(final).encode("utf-8"))
                z.write(STATIC_ROOT + '/main/readme/README_geojson.txt', arcname="README_geojson.txt")
            response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name
        else:
            print('********', 'csv', '********')
            dictform = json.loads(geojson.dumps(final))
            community_frames = []
            for i, entry in enumerate(dictform["features"]):
                row_dict = dict()
                if 'block_group_ids' in entry['properties']:
                    row_dict['BLOCKID'] = entry['properties']['block_group_ids']
                elif 'census_block_ids' in entry['properties']:
                    row_dict['BLOCKID'] = entry['properties']['census_block_ids']
                else:
                    break
                row_dict['DISTRICT'] = [i + 1] * len(row_dict['BLOCKID'])
                community_frames.append(pandas.DataFrame(row_dict))
            df = pandas.concat(community_frames) if community_frames else pandas.DataFrame()
            comm_csv = df.to_csv(index=False)
            response = HttpResponse(content_type='application/zip')
            with zipfile.ZipFile(response, "w") as z:
                z.writestr('%s.csv' % export_name, comm_csv)
                z.write(STATIC_ROOT + '/main/readme/README_csv.txt', arcname="README_csv.txt")
            response['Content-Disposition'] = 'attachment; filename=%s.zip' % export_name

        return response


def s3_geojson_export(s3response, query, request):
    strobject = s3response["Body"].read().decode("utf-8")
    mapentry = geojson.loads(strobject)
    gj = rewind(mapentry)
    if request.user.is_authenticated:
        is_org_leader = query.organization and (
            request.user.is_org_admin(query.organization_id)
        )
        if is_org_leader or request.user == query.user:
            gj["properties"]["author_name"] = query.user_name
            for a in Address.objects.filter(entry=query):
                addy = (
                    a.street + " " + a.city + ", " + a.state + " " + a.zipcode
                )
                gj["properties"]["address"] = addy
    return gj


# ******************************************************************************#


class ReportView(View):
    def post(self, request, **kwargs):
        cid = request.POST["cid"]
        email = request.POST["email"]

        org_slug = request.POST["org_slug"].replace("/", "")
        drive_slug = request.POST["drive_slug"].replace("/", "")

        community = CommunityEntry.objects.get(id=cid)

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
