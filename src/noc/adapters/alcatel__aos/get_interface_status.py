# ----------------------------------------------------------------------
# Alcatel.AOS.get_interface_status
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem
from noc.core.mib import mib

from .profile import AlcatelAOSProfile


class Script(BaseGetInterfaceStatus[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_interface_status"
    rx_line = re.compile(
        r"(?P<interface>\S+)\s+\S+\s+(?P<status>up|down)\s+\S+\d*\s+\d*",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                # IF-MIB::ifName, IF-MIB::ifOperStatus
                for i, n, s in self.snmp.join([mib["IF-MIB::ifName"], mib["IF-MIB::ifOperStatus"]]):
                    r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)
        r = []
        for match in self.rx_line.finditer(self.cli("show interfaces port")):
            r.append(
                {
                    "interface": match.group("interface"),
                    "status": match.group("status").lower() == "up",
                }
            )
        return cast("list[GetInterfaceStatusItem]", r)
