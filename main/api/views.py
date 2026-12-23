from django.shortcuts import get_object_or_404
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny

from ..models import Drive, Organization, State
from .serializers import (
    DrivePageSerializer,
    OrganizationSerializer,
    StateRedistrictingSerializer,
)


class DrivePageApiView(RetrieveAPIView):
    """
    What the drive's public page shows. Anyone who has the slug may read it,
    private drives included; being private only limits who may submit to one.
    """

    permission_classes = [AllowAny]
    queryset = Drive.objects.select_related("organization")
    serializer_class = DrivePageSerializer
    lookup_field = "slug"


class StateApiView(RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset = State.objects.all()
    serializer_class = StateRedistrictingSerializer

    def get_object(self):
        return get_object_or_404(State, abbr=self.kwargs["abbreviation"].upper())


class OrganizationListApiView(ListAPIView):
    """Every organization, as listed on the public partners page."""

    permission_classes = [AllowAny]
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer


class OrganizationApiView(RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    lookup_field = "slug"
