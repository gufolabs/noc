# ---------------------------------------------------------------------
# C3Solution.PDU.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# NOC modules

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces
from noc.core.mib import mib

from .profile import C3SolutionPDUProfile


class Script(BaseGetInterfaces[C3SolutionPDUProfile]):
    name = "C3Solution.PDU.get_interfaces"

    def get_hints(self, ifname: str, iftype: str) -> list[str]:
        if ifname.startswith("eth"):
            return ["noc::interface::role::uplink"]

    def clean_iftype(self, ifname, ifindex):
        iftype = self.snmp.get(mib["IF-MIB::ifType", ifindex], cached=True)
        return self.profile.get_interface_type(iftype)
