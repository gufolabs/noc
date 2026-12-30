# ---------------------------------------------------------------------
# Alentis.NetPing.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces
from noc.core.ip import IPv4

from .profile import AlentisNetPingProfile


class Script(BaseGetInterfaces[AlentisNetPingProfile]):
    name = "Alentis.NetPing.get_interfaces"

    def execute(self, **kwargs: Any) -> list[GetInterfaces]:
        data = self.profile.var_data(self, "/setup_get.cgi")
        ip = data["ip"].encode("UTF8")
        mask = IPv4.netmask_to_len(data["mask"].encode("UTF8"))

        iface = {
            "name": "Fa1",
            "admin_status": True,
            "oper_status": True,
            "type": "physical",
            "description": data["location"].encode("UTF8"),
            "mac": data["mac"].encode("UTF8"),
            "subinterfaces": [
                {
                    "name": "Fa1",
                    "admin_status": True,
                    "oper_status": True,
                    "type": "physical",
                    "description": data["hostname"].encode("UTF8"),
                    "mac": data["mac"].encode("UTF8"),
                    "enabled_afi": ["IPv4"],
                    "ipv4_addresses": [f"{ip}/{mask}"],
                }
            ],
        }
        return cast("list[GetInterfaces]", [{"interfaces": [iface]}])
