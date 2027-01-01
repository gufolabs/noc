# ---------------------------------------------------------------------
# Beward.BD.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces
from noc.core.ip import IPv4
from noc.core.script.http.base import HTTPError

from .profile import BewardBDProfile


class Script(BaseGetInterfaces[BewardBDProfile]):
    name = "Beward.BD.get_interfaces"

    def execute(self, **kwargs: Any) -> list[GetInterfaces]:
        res = self.http.get(
            "/cgi-bin/admin/param.cgi?action=list", json=False, cached=True, use_basic=True
        )
        r = {}
        if "Permission denied" in res:
            msg = "Permission denied"
            raise HTTPError(msg)
        for x in res.splitlines():
            if not x:
                continue
            try:
                k, v = x.split("=")
            except ValueError:
                continue
            r[k] = v
        interfaces = []
        ifname = "eth0"
        status = "Up"
        # enabled_afi = ["IPv4"]
        mac = r["root.Network.eth0.MACAddress"]
        ip = r["root.Network.eth0.IPAddress"]
        mask = r["root.Network.eth0.SubnetMask"]
        ip_addr = IPv4(ip, netmask=mask).prefix_str

        iface = {
            "name": ifname,
            "type": "physical",
            "admin_status": status == "Up",
            "oper_status": status == "Up",
            "hints": ["noc::interface::role::uplink"],
            "subinterfaces": [
                {
                    "name": ifname,
                    "admin_status": status == "Up",
                    "oper_status": status == "Up",
                    "ipv4_addresses": [ip_addr],
                    "mac": mac,
                }
            ],
        }
        interfaces.append(iface)
        return cast("list[GetInterfaces]", [{"interfaces": interfaces}])
