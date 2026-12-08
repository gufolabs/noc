# ---------------------------------------------------------------------
# NSGATE.NIS.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces
from noc.core.mib import mib

from .profile import NSGATENISProfile


class Script(BaseGetInterfaces[NSGATENISProfile]):
    name = "NSGATE.NIS.get_interfaces"

    SNMP_IF_DESCR_TABLE = "IF-MIB::ifName"

    def clean_iftype(self, ifname, ifindex):
        iftype = self.snmp.get(mib["IF-MIB::ifType", ifindex], cached=True)
        return self.profile.get_interface_type(iftype)
