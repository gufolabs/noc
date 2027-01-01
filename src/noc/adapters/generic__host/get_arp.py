# ----------------------------------------------------------------------
# Generic.Host.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem
from noc.core.mac import MAC
from noc.core.mib import mib
from noc.core.snmp.render import render_mac

from .profile import GenericHostProfile


class Script(BaseGetARP[GenericHostProfile]):
    name = "Generic.Host.get_arp"
    cache = True

    def execute_snmp(self, vrf=None, **kwargs) -> list[GetARPItem]:
        r = []
        names = {x: y for y, x in self.scripts.get_ifindexes().items()}
        for oid, mac in self.snmp.getnext(
            mib["RFC1213-MIB::ipNetToMediaPhysAddress"],
            display_hints={mib["RFC1213-MIB::ipNetToMediaPhysAddress"]: render_mac},
        ):
            ifindex, ip = oid[21:].split(".", 1)
            ifname = names.get(int(ifindex))
            if ifname and mac:
                r.append({"ip": ip, "mac": MAC(mac), "interface": ifname})
            elif ifname:
                r.append({"ip": ip, "interface": ifname})
        return cast("list[GetARPItem]", r)
