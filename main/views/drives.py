from ..models import (
    Drive,
    # Image
)
from django.shortcuts import get_object_or_404
from .vue_page import render_vue_page
from django.urls import reverse, reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

# from django.views.generic.detail import SingleObjectMixin
from django.views.generic import (
    ListView,
    View,
)

# from django.shortcuts import render
# # from ..forms import ImageForm

class DriveView(View):
    """The public page of one drive; DrivePage.vue fetches and draws it."""

    def get(self, request, slug):
        drive = get_object_or_404(Drive, slug=slug)
        return render_vue_page(
            request,
            "DrivePage",
            page_data={"api_url": reverse("main:api_drive_page", args=[drive.slug])},
            page_type="drive-page",
        )

