# ---------------------------------------------------------------------
# Eltex.LTP16N.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces

from .profile import EltexLTP16NProfile


class Script(BaseGetInterfaces[EltexLTP16NProfile]):
    name = "Eltex.LTP16N.get_interfaces"

    def execute_snmp(self, **kwargs) -> list[GetInterfaces]:
        interfaces = []
        ifname = self.scripts.get_ifindexes()
        ifname = {value: key for key, value in ifname.items()}
        n = self.profile.get_count_pon_ports(self)  # PON-ports

        # PON-port
        ifstatus = {}
        for oid, v in self.snmp.getnext("1.3.6.1.4.1.35265.1.209.4.3.1.1.3", cached=True):
            sindex = oid[len("1.3.6.1.4.1.35265.1.209.4.3.1.1.3") + 1 :].split(".")[1]
            v = False
            if v == 4:
                v = True
            ifstatus[str(sindex)] = v

        # Front-port
        for oid, v in self.snmp.getnext("1.3.6.1.4.1.35265.1.209.1.6.2.1.2", cached=True):
            sindex = oid[len("1.3.6.1.4.1.35265.1.209.1.6.2.1.2") + 1 :]
            sindex = int(sindex) + n
            v = False
            if v == 1:
                v = True
            ifstatus[str(sindex)] = v

        ifdescr = {}
        for oid, v in self.snmp.getnext("1.3.6.1.4.1.35265.1.209.1.6.4.1.5", cached=True):
            sindex = oid[len("1.3.6.1.4.1.35265.1.209.1.6.4.1.5") + 1 :]
            sindex = int(sindex) + n
            ifdescr[str(sindex)] = v

        for i in ifname:
            iface = {
                "name": ifname[i],
                "type": "physical",
                "admin_status": ifstatus[i],
                "oper_status": ifstatus[i],
                "description": ifdescr.get(i),
                "snmp_ifindex": i,
                "subinterfaces": [
                    {
                        "name": ifname[i],
                        "admin_status": ifstatus[i],
                        "oper_status": ifstatus[i],
                        "enabled_afi": ["BRIDGE"],
                        "snmp_ifindex": i,
                    }
                ],
            }

            interfaces.append(iface)
        return cast("list[GetInterfaces]", [{"interfaces": interfaces}])
