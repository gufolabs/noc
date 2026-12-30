# ---------------------------------------------------------------------
# Zyxel.ZyNOS.get_interface_status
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
from noc.core.mib import mib

from .profile import ZyxelZyNOSProfile


class Script(BaseGetInterfaceStatus[ZyxelZyNOSProfile]):
    name = "Zyxel.ZyNOS.get_interface_status"
    rx_link = re.compile(
        r"Port Info\s+Port NO\.\s+:(?P<interface>\d+)\s*Link"
        r"\s+:(?P<status>(1[02]+[MG]/[FH]\s*(Copper|SFP)?)|Down)",
        re.MULTILINE | re.IGNORECASE,
    )
    cache = True

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                if interface is None:
                    # Get all interfaces
                    for i, n, s in self.snmp.join(
                        [mib["IF-MIB::ifName"], mib["IF-MIB::ifOperStatus"]]
                    ):
                        if i > 1023:
                            break
                        if n == "enet0":
                            continue  # Skip outbound management
                        r.append({"interface": n, "status": s == 1})
                    if r:
                        return cast("list[GetInterfaceStatusItem]", r)
                else:
                    # Get single interface
                    n = self.snmp.get(mib["IF-MIB::ifName", int(interface)])
                    s = self.snmp.get(mib["IF-MIB::ifOperStatus", int(interface)])
                    return [{"interface": n, "status": s == 1}]
        self.logger.info("Nothing get on SNMP, go to CLI")
        # Fallback to CLI
        if interface is None:
            interface = "*"
        try:
            s = self.cli(f"show interfaces {interface}")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e

        r = []
        for match in self.rx_link.finditer(s):
            r.append(
                {
                    "interface": match.group("interface"),
                    "status": match.group("status").lower() != "down",
                }
            )
        return cast("list[GetInterfaceStatusItem]", r)
