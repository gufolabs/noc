# ---------------------------------------------------------------------
# NAG.SNR_eNOS.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem
from noc.core.mib import mib

from .profile import NAGSNReNOSProfile


class Script(BaseGetInterfaceStatus[NAGSNReNOSProfile]):
    name = "NAG.SNR_eNOS.get_interface_status"

    def execute_snmp(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        for n, s in self.snmp.join_tables(mib["IF-MIB::ifName"], mib["IF-MIB::ifOperStatus"]):
            if n[:2] == "xe" or n[:2] == "ge":
                pass
            else:
                continue
            if interface:
                if n == interface:
                    r.append({"interface": n, "status": int(s) == 1})
            else:
                r.append({"interface": n, "status": int(s) == 1})
        return cast("list[GetInterfaceStatusItem]", r)
