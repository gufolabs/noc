# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetInterfaceStatus[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_interface_status"
    rx_line = re.compile(
        r"^(?P<interface>\S+\s*\d+(\/\d+)?)\s+(?P<status>up|down)\s+\d+\s+"
        r"(Unknown|Half|Full)\s+\S+\s+(copper|fiber)\s*$",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        # Not tested. Must be identical in different vendors
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                # IF-MIB::ifName, IF-MIB::ifOperStatus
                for n, s in self.snmp.join_tables("1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"):
                    # ifOperStatus up(1)
                    r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)
        # Fallback to CLI
        r = []
        for match in self.rx_line.finditer(self.cli("show interfaces status")):
            r.append(
                {
                    "interface": match.group("interface"),
                    "status": match.group("status").lower() == "up",
                }
            )
        return cast("list[GetInterfaceStatusItem]", r)
