"""Everything under /api/."""
from django.urls import path

from . import map_pages
from . import dashboard, entry, views

ORGANIZATION = "dashboard/organizations/<int:organization_pk>/"
DRIVE = ORGANIZATION + "drives/<uuid:drive_pk>/"

urlpatterns = [
    path("entry/<str:abbreviation>/", entry.EntryApiView.as_view(), name="api_entry"),
    path(
        "entry/<str:abbreviation>/drive/<slug:drive_slug>/",
        entry.EntryApiView.as_view(),
        name="api_drive_entry",
    ),
    path("dashboard/", dashboard.DashboardApiView.as_view(), name="api_dashboard"),
    path(
        "dashboard/organizations/",
        dashboard.CreateOrganizationApiView.as_view(),
        name="api_create_organization",
    ),
    path(ORGANIZATION, dashboard.ManagedOrganizationApiView.as_view(), name="api_managed_organization"),
    path(ORGANIZATION + "members/", dashboard.MembersApiView.as_view(), name="api_members"),
    path(ORGANIZATION + "drives/", dashboard.CreateDriveApiView.as_view(), name="api_create_drive"),
    path(DRIVE, dashboard.ManagedDriveApiView.as_view(), name="api_managed_drive"),
    path(DRIVE + "allowlist/", dashboard.AllowListApiView.as_view(), name="api_allowlist"),
    path(
        DRIVE + "allowlist/upload/",
        dashboard.AllowListUploadApiView.as_view(),
        name="api_allowlist_upload",
    ),
    path(
        DRIVE + "allowlist/<int:entry_pk>/",
        dashboard.AllowListEntryApiView.as_view(),
        name="api_allowlist_entry",
    ),
    path("states/<str:abbreviation>/", views.StateApiView.as_view(), name="api_state"),
    path("organizations/", views.OrganizationListApiView.as_view(), name="api_organizations"),
    path("organizations/<slug:slug>/", views.OrganizationApiView.as_view(), name="api_organization"),
    path("drives/<slug:slug>/", views.DrivePageApiView.as_view(), name="api_drive_page"),
    path("maps/state/<str:state>/", map_pages.StateMapApiView.as_view(), name="api_state_map"),
    path("maps/partner/<slug:slug>/", map_pages.PartnerMapApiView.as_view(), name="api_partner_map"),
    path(
        "maps/partner/<slug:slug>/<slug:drive_slug>/",
        map_pages.PartnerMapApiView.as_view(),
        name="api_partner_map",
    ),
    path("my-communities/", map_pages.MyCommunitiesApiView.as_view(), name="api_my_communities"),
    path(
        "my-communities/<uuid:entry_id>/",
        map_pages.MyCommunityApiView.as_view(),
        name="api_my_community",
    ),
    path("submissions/<uuid:entry_id>/", map_pages.SubmissionApiView.as_view(), name="api_submission"),
    path(
        "submissions/<uuid:entry_id>/drive/",
        map_pages.SubmissionDriveApiView.as_view(),
        name="api_submission_drive",
    ),
]
