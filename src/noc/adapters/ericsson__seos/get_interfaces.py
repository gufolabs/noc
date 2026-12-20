# ---------------------------------------------------------------------
# Ericsson.SEOS.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# NOC modules

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces
from noc.core.mib import mib

from .profile import EricssonSEOSProfile


class Script(BaseGetInterfaces[EricssonSEOSProfile]):
    name = "Ericsson.SEOS.get_interfaces"
    cache = True

    INTERFACE_TYPES = {
        1: "physical",
        6: "physical",  # ethernetCsmacd
        18: "physical",  # E1 - ds1
        23: "physical",  # ppp
        24: "loopback",  # softwareLoopback
        117: "physical",  # gigabitEthernet
        131: "tunnel",  # tunnel
        135: "SVI",  # l2vlan
        161: "aggregated",  # ieee8023adLag
        53: "SVI",  # propVirtual
        54: "physical",  # propMultiplexor
    }

    def clean_iftype(self, ifname: str, ifindex: int | None = None) -> str:
        if not getattr(self, "_iftype_map", None):
            self._iftype_map = {
                int(oid.split(".")[-1]): iftype
                for oid, iftype in self.snmp.getnext(mib["IF-MIB::ifType"])
            }
        return self.INTERFACE_TYPES.get(self._iftype_map[ifindex], "other")

    def is_subinterface(self, iface) -> bool:
        return False
