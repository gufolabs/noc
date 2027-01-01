# ---------------------------------------------------------------------
# Telecom.CPE.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem
from noc.core.mib import mib

from .profile import TelecomCPEProfile


class Script(BaseGetInterfaceStatus[TelecomCPEProfile]):
    name = "Telecom.CPE.get_interface_status"

    def execute_snmp(self, interface=None, **kwargs) -> list[GetInterfaceStatusItem]:
        # Get interface status
        r = []
        for i, n, s in self.snmp.join([mib["IF-MIB::ifName"], mib["IF-MIB::ifOperStatus"]]):
            iface = self.profile.convert_interface_name(n)
            if interface and interface == iface:
                return [{"interface": iface, "status": int(s) == 1}]
            r.append({"interface": iface, "status": int(s) == 1})
        return cast("list[GetInterfaceStatusItem]", r)
