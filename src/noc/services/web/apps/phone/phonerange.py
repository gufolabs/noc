# ---------------------------------------------------------------------
# phone.phonerange application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.http import HttpRequest
from mongoengine.queryset import Q

# NOC modules
from noc.core.i18n import t
from noc.models.phonerange import PhoneRange
from noc.models.resourcegroup import ResourceGroup
from noc.services.web.base.extdocapplication import ExtDocApplication, api
from noc.services.web.base.mixins.state import StateMixin


class PhoneRangeApplication(StateMixin, ExtDocApplication):
    """
    PhoneRange application
    """

    title = t("app-title-phonerange")
    menu = [t("nav-phonerange")]
    model = PhoneRange
    parent_model = PhoneRange
    parent_field = "parent"
    query_fields = ["name__icontains", "description__icontains", "from_number__startswith"]
    resource_group_fields = [
        "static_service_groups",
        "effective_service_groups",
        "static_client_groups",
        "effective_client_groups",
    ]

    def field_total_numbers(self, o):
        return o.total_numbers

    def instance_to_lookup(self, o, fields=None):
        return {"id": str(o.id), "label": str(o), "has_children": o.has_children}

    def instance_to_dict(self, o, fields=None, nocustom: bool = False):
        def sg_to_list(items):
            return [
                {"group": str(x), "group__label": str(ResourceGroup.get_by_id(x))} for x in items
            ]

        data = super().instance_to_dict(o, fields, nocustom)
        # Expand resource groups fields
        for fn in self.resource_group_fields:
            data[fn] = sg_to_list(data.get(fn) or [])
        return data

    def clean(self, data):
        # Clean resource groups
        for fn in self.resource_group_fields:
            if fn.startswith("effective_") and fn in data:
                del data[fn]
                continue
            data[fn] = [x["group"] for x in (data.get(fn) or [])]
        # Clean other
        return super().clean(data)

    @api.get(r"^(?P<id>[0-9a-f]{24})/get_path/$", access="read")
    def api_get_path(self, request: HttpRequest, id):
        o = self.get_object_or_404(PhoneRange, id=id)
        path = [p for p in (PhoneRange.get_by_id(r) for r in o.get_path()) if p is not None]
        return {
            "data": [
                {"id": str(p.id), "level": path.index(p) + 1, "label": str(p.name)} for p in path
            ]
        }

    def get_Q(self, request: HttpRequest, query):
        q = super().get_Q(request, query)
        q |= Q(from_number__lte=query, to_number__gte=query)
        return q
