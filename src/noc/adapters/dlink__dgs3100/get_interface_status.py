# ---------------------------------------------------------------------
# DLink.DGS3100.get_interface_status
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

from .profile import DLinkDGS3100Profile


class Script(BaseGetInterfaceStatus[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_interface_status"
    rx_line = re.compile(
        r"^\s*(?P<interface>\S+)\s+(Enabled|Disabled)\s+\S+\s+"
        r"(?P<status>.+)\s+(Enabled|Disabled)\s*$",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        # Not tested. Must be identical in different vendors
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                # IF-MIB::ifName, IF-MIB::ifOperStatus
                for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
                    if not n.startswith("802.1Q Encapsulation Tag"):
                        if interface is not None and interface == n:
                            r.append({"interface": n, "status": int(s) == 1})
                        else:
                            r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)
        # Fallback to CLI
        if interface is None:
            interface = "all"
        try:
            s = self.cli(f"show ports {interface}")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e

        r = []
        for match in self.rx_line.finditer(s):
            r.append(
                {
                    "interface": match.group("interface"),
                    "status": match.group("status").strip() != "Link Down",
                }
            )
        return cast("list[GetInterfaceStatusItem]", r)
