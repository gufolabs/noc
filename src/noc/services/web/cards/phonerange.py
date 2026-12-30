# ---------------------------------------------------------------------
# PhoneRange card handler
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.models.phonenumber import PhoneNumber
from noc.models.phonerange import PhoneRange
from noc.models.resourcegroup import ResourceGroup

from .base import BaseCard


class PhoneRangeCard(BaseCard):
    name = "phonerange"
    default_template_name = "phonerange"
    model = PhoneRange

    def get_data(self) -> dict[str, Any]:
        # Resource groups
        # Service groups (i.e. server)
        static_services = set(self.object.static_service_groups)
        service_groups = []
        for rg_id in self.object.effective_service_groups:
            rg = ResourceGroup.get_by_id(rg_id)
            if rg is None:
                continue
            service_groups.append(
                {
                    "id": rg_id,
                    "name": rg.name,
                    "technology": rg.technology,
                    "is_static": rg_id in static_services,
                }
            )
        # Client groups (i.e. client)
        static_clients = set(self.object.static_client_groups)
        client_groups = []
        for rg_id in self.object.effective_client_groups:
            rg = ResourceGroup.get_by_id(rg_id)
            if rg is None:
                continue
            client_groups.append(
                {
                    "id": rg_id,
                    "name": rg.name,
                    "technology": rg.technology,
                    "is_static": rg_id in static_clients,
                }
            )
        return {
            "object": self.object,
            "path": [PhoneRange.get_by_id(p) for p in PhoneRange.get_path(self.object)[:-1]],
            "ranges": PhoneRange.objects.filter(
                dialplan=self.object.dialplan.id, parent=self.object.id
            ).order_by("from_number"),
            "numbers": PhoneNumber.objects.filter(
                dialplan=self.object.dialplan.id, phone_range=self.object.id
            ),
            "service_groups": service_groups,
            "client_groups": client_groups,
        }

    @classmethod
    def search(cls, handler, query):
        return [
            {
                "scope": "phonerange",
                "id": str(p.id),
                "label": f"{p.name} ({p.from_number} - {p.to_number})",
            }
            for p in PhoneRange.objects.filter(
                from_number__lte=query, to_number__gte=query
            ).order_by("-from_number", "to_number")
        ]
