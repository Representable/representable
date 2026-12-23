"""
What organization admins manage: organizations, their admins, drives and
invite lists. Every endpoint below an organization is limited to its admins.
"""

import re
from itertools import islice

from django.core.mail import EmailMessage
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.html import escape
from rest_framework import status
from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import AllowList, Drive, Membership, Organization, User
from .dashboard_serializers import (
    AddMemberSerializer,
    AllowListEntrySerializer,
    AllowListUploadSerializer,
    DashboardDriveSerializer,
    DashboardOrganizationSerializer,
    MemberSerializer,
    drive_links,
    organization_links,
)

ALLOWLIST_UPLOAD_MAXIMUM_LINES = 5001


class IsOrganizationAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_org_admin(view.kwargs["organization_pk"])


class OrganizationAdminMixin:
    permission_classes = [IsAuthenticated, IsOrganizationAdmin]

    def get_organization(self):
        return get_object_or_404(Organization, pk=self.kwargs["organization_pk"])

    def get_drive(self):
        # the admin check only covers the organization in the URL
        return get_object_or_404(
            Drive,
            pk=self.kwargs["drive_pk"],
            organization_id=self.kwargs["organization_pk"],
        )


class DashboardApiView(APIView):
    def get(self, request):
        return Response(
            {
                "organizations": [
                    {"id": organization.id, "name": organization.name, **organization_links(organization)}
                    for organization in request.user.get_organizations()
                ]
            }
        )


class CreateOrganizationApiView(CreateAPIView):
    serializer_class = DashboardOrganizationSerializer

    def perform_create(self, serializer):
        organization = serializer.save()
        Membership.objects.create(member=self.request.user, organization=organization)


class ManagedOrganizationApiView(OrganizationAdminMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = DashboardOrganizationSerializer

    def get_object(self):
        return self.get_organization()


class MembersApiView(OrganizationAdminMixin, APIView):
    def get(self, request, organization_pk):
        organization = self.get_organization()
        members = Membership.objects.filter(organization=organization).select_related("member")
        return Response(
            {
                "organization": {"name": organization.name, **organization_links(organization)},
                "members": MemberSerializer(members.order_by("date_joined", "pk"), many=True).data,
            }
        )

    def post(self, request, organization_pk):
        serializer = AddMemberSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member = User.objects.filter(email__iexact=serializer.validated_data["email"]).first()
        if not member:
            return Response(
                {"email": ["User with the provided email does not exist"]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        organization = self.get_organization()
        if not Membership.objects.filter(organization=organization, member=member).exists():
            Membership.objects.create(member=member, organization=organization)
        return Response(status=status.HTTP_201_CREATED)


class CreateDriveApiView(OrganizationAdminMixin, CreateAPIView):
    serializer_class = DashboardDriveSerializer

    def create(self, request, *args, **kwargs):
        if not request.user.emailaddress_set.filter(verified=True).exists():
            return Response(
                {"detail": "Verify your email address before creating a drive."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(organization=self.get_organization())


class ManagedDriveApiView(OrganizationAdminMixin, RetrieveUpdateDestroyAPIView):
    serializer_class = DashboardDriveSerializer

    def get_object(self):
        return self.get_drive()


class AllowListApiView(OrganizationAdminMixin, APIView):
    """A drive's invite list. Adding one address also emails it an invitation."""

    def get(self, request, organization_pk, drive_pk):
        drive = self.get_drive()
        return Response(
            {
                "drive": {"name": drive.name, **drive_links(drive)},
                "organization": {"name": drive.organization.name, **organization_links(drive.organization)},
                "entries": AllowListEntrySerializer(
                    AllowList.objects.filter(drive=drive), many=True
                ).data,
            }
        )

    def post(self, request, organization_pk, drive_pk):
        drive = self.get_drive()
        serializer = AllowListEntrySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        if not AllowList.objects.filter(email=email, drive=drive).exists():
            AllowList.objects.create(email=email, organization=drive.organization, drive=drive)
            send_drive_invitation(drive, email)
        return Response(status=status.HTTP_201_CREATED)


class AllowListUploadApiView(OrganizationAdminMixin, APIView):
    """Adds every address found in an uploaded file, without emailing them."""

    def post(self, request, organization_pk, drive_pk):
        drive = self.get_drive()
        serializer = AllowListUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        for line in islice(serializer.validated_data["file"], ALLOWLIST_UPLOAD_MAXIMUM_LINES):
            for email_match in re.findall(rb"[\w\.-]+@[\w\.-]+\.\w+", line):
                AllowList.objects.get_or_create(
                    email=email_match.decode("utf-8"),
                    organization=drive.organization,
                    drive=drive,
                )
        return Response(status=status.HTTP_201_CREATED)


class AllowListEntryApiView(OrganizationAdminMixin, APIView):
    def delete(self, request, organization_pk, drive_pk, entry_pk):
        get_object_or_404(AllowList, pk=entry_pk, drive=self.get_drive()).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


def send_drive_invitation(drive, email):
    entry_path = reverse("main:entry") + f"drive/{drive.slug}/{drive.state.lower()}"
    invitation_email = EmailMessage(
        "You've Been Invited to a Representable Mapping Drive",
        "Hello! <br> You've been invited to a Representable drive called "
        + escape(drive.name)
        + ". <br> Access the submission form at <a href=https://representable.org"
        + entry_path
        + "> this link </a>. <br> Remember to sign in or sign up with this email address.",
        "no-reply@representable.org",
        [email],
    )
    invitation_email.content_subtype = "html"
    invitation_email.send()
