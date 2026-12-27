# ---------------------------------------------------------------------
# PhoneNumber card handler
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.models.phonenumber import PhoneNumber
from noc.models.phonerange import PhoneRange
from noc.models.resourcegroup import ResourceGroup

from .base import BaseCard


class PhoneNumberCard(BaseCard):
    name = "phonenumber"
    default_template_name = "phonenumber"
    model = PhoneNumber

    def get_data(self):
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
            "path": [PhoneRange.get_by_id(p) for p in PhoneRange.get_path(self.object.phone_range)],
            "service_groups": service_groups,
            "client_groups": client_groups,
        }

    @classmethod
    def search(cls, handler, query):
        return [
            {
                "scope": "phonenumber",
                "id": str(p.id),
                "label": f"{p.dialplan.name}: {p.number}",
            }
            for p in PhoneNumber.objects.filter(number=query)
        ]
