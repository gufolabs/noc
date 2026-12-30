# ---------------------------------------------------------------------
# Cisco.IOS.get_interface_status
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

from .profile import CiscoIOSProfile

rx_interface_status = re.compile(
    r"^(?P<interface>.+?)\s+is\s+\S+,\s+line\s+protocol\s+is\s+(?P<status>up|down).*$",
    re.IGNORECASE,
)


class Script(BaseGetInterfaceStatus[CiscoIOSProfile]):
    name = "Cisco.IOS.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                # IF-MIB::ifName, IF-MIB::ifOperStatus
                for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
                    # ifOperStatus up(1)
                    if (
                        n.startswith("Stack")
                        or n.startswith("Voice")
                        or n.startswith("SPAN")
                        or n.startswith("VLAN-")
                    ):
                        continue
                    if interface and interface == self.profile.convert_interface_name(n):
                        return [{"interface": n, "status": int(s) == 1}]
                    r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)
        # Fallback to CLI
        r = []
        if interface:
            cmd = f"show interface {interface} | include line protocol is"
        else:
            cmd = "show interface | include line protocol is"

        for l in self.cli(cmd).splitlines():
            match = rx_interface_status.match(l)
            if match:
                r.append(
                    {"interface": match.group("interface"), "status": match.group("status") == "up"}
                )
        return cast("list[GetInterfaceStatusItem]", r)
