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

"""
The dashboard pages. Each is a Vue page that reads and writes through
main/api/dashboard.py; the same access checks apply to both.
"""

from allauth.account.models import EmailAddress, EmailConfirmationHMAC
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views import View

from ..emails import primary_email_address
from ..models import Drive
from .vue_page import MAP_LOOKUP_SCRIPTS, render_vue_page


class OrgAdminRequiredMixin(UserPassesTestMixin):
    """
    Checks if the user has administrative permissions for the given organization (checked through the pk field)
    """

    def test_func(self):
        return self.request.user.is_org_admin(self.kwargs["pk"])


def render_dashboard_page(request, page_component, title, page_data):
    return render_vue_page(
        request,
        page_component,
        page_data=page_data,
        title=title,
        is_search_indexed=False,
        is_text_page=False,
        classic_scripts=MAP_LOOKUP_SCRIPTS[:1],
    )


class IndexView(LoginRequiredMixin, View):
    def get(self, request):
        return render_dashboard_page(
            request, "DashboardPage", "Dashboard", {"api_url": reverse("main:api_dashboard")}
        )


class CreateOrg(LoginRequiredMixin, View):
    def get(self, request):
        return render_dashboard_page(
            request,
            "OrganizationFormPage",
            "Create an Organization",
            {"create_url": reverse("main:api_create_organization")},
        )


class OrganizationAdminPage(LoginRequiredMixin, OrgAdminRequiredMixin, View):
    """A page about one organization, or one of its drives"""

    page_component = None
    title = ""
    api_url_name = None

    def get(self, request, slug, pk, cam_pk=None):
        url_args = [pk]
        if cam_pk:
            # the admin check only covers the organization in the URL
            get_object_or_404(Drive, pk=cam_pk, organization_id=pk)
            url_args.append(cam_pk)
        return render_dashboard_page(
            request,
            self.page_component,
            self.title,
            {"api_url": reverse(self.api_url_name, args=url_args)},
        )


class HomeOrg(OrganizationAdminPage):
    page_component = "OrganizationHomePage"
    title = "Organization Dashboard"
    api_url_name = "main:api_managed_organization"


class EditOrg(OrganizationAdminPage):
    page_component = "OrganizationFormPage"
    title = "Edit Organization Details"
    api_url_name = "main:api_managed_organization"


class ManageOrg(OrganizationAdminPage):
    page_component = "OrganizationMembersPage"
    title = "Manage Users"
    api_url_name = "main:api_members"


class CreateDrive(OrganizationAdminPage):
    page_component = "DriveFormPage"
    title = "Create a Drive"
    api_url_name = "main:api_managed_organization"

    def get(self, request, slug, pk):
        # creating a drive needs a verified address, so send the link again
        if not EmailAddress.objects.filter(user=request.user, verified=True).exists():
            EmailConfirmationHMAC(email_address=primary_email_address(request.user)).send(request, False)
        return super().get(request, slug, pk)


class DriveHome(OrganizationAdminPage):
    page_component = "DriveHomePage"
    title = "Drive Dashboard"
    api_url_name = "main:api_managed_drive"


class UpdateDrive(OrganizationAdminPage):
    page_component = "DriveFormPage"
    title = "Update your Drive"
    api_url_name = "main:api_managed_drive"


class AllowListManage(OrganizationAdminPage):
    page_component = "AllowListPage"
    title = "Manage Invite List"
    api_url_name = "main:api_allowlist"
