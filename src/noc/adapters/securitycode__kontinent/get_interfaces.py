# ---------------------------------------------------------------------
# SecurityCode.Kontinent.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces
from noc.core.mib import mib

from .profile import SecurityCodeKontinentProfile


class Script(BaseGetInterfaces[SecurityCodeKontinentProfile]):
    name = "SecurityCode.Kontinent.get_interfaces"

    def clean_iftype(self, ifname, ifindex):
        iftype = self.snmp.get(mib["IF-MIB::ifType", ifindex], cached=True)
        return self.profile.get_interface_type(iftype)
