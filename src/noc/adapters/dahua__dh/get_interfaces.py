# ---------------------------------------------------------------------
# Dahua.DH.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces
from noc.core.ip import IPv4

from .profile import DahuaDHProfile


class Script(BaseGetInterfaces[DahuaDHProfile]):
    name = "Dahua.DH.get_interfaces"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetInterfaces]:
        res = self.http.get("/cgi-bin/configManager.cgi?action=getConfig&name=Network")
        # "getInterfaces"
        r = []
        if res:
            res = self.profile.parse_equal_output(res)
            name = res["table.Network.DefaultInterface"]
            iface = {
                "name": name,
                "type": "physical",
                "admin_status": True,
                "oper_status": True,
                "hints": ["noc::interface::role::uplink"],
                "mtu": res[f"table.Network.{name}.MTU"],
                "mac": res[f"table.Network.{name}.PhysicalAddress"],
            }
            ip_address = f"{res[f'table.Network.{name}.IPAddress']}/{IPv4.netmask_to_len(res[f'table.Network.{name}.SubnetMask'])}"

            sub = {
                "name": name,
                "admin_status": True,
                "oper_status": True,
                "mac": res[f"table.Network.{name}.PhysicalAddress"],
                "enabled_afi": ["IPv4"],
                "ipv4_addresses": [ip_address],
            }
            iface["subinterfaces"] = [sub]
            r.append(iface)

        return cast("list[GetInterfaces]", [{"interfaces": r}])
