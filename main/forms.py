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
from django import forms
from django.forms import ModelForm

from .models import Address, CommunityEntry


class AddressForm(ModelForm):
    class Meta:
        model = Address
        fields = ["city", "state", "zipcode", "street"]


class CommunityForm(ModelForm):
    class Meta:
        model = CommunityEntry
        # these are set by the server, so a request cannot choose them
        exclude = (
            "user",
            "entry_ID",
            "organization",
            "drive",
            "admin_approved",
            "private",
            "state",
            "state_obj",
            # no longer drawn or sent
            "user_polygon",
            "census_blocks_polygon_array",
        )

    def clean(self):
        """At least one of the interest fields must be filled out."""
        interest_fields = (
            "cultural_interests",
            "economic_interests",
            "comm_activities",
            "other_considerations",
            "custom_response",
        )
        if all(self.cleaned_data.get(field_name) == "" for field_name in interest_fields):
            raise forms.ValidationError({"cultural_interests": "Blank interest fields."})
