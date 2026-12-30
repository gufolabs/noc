# ---------------------------------------------------------------------
# Cisco.NXOS.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import CiscoNXOSProfile


class Script(BaseGetARP[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>(\d{1,3}\.){3}\d{1,3})\s+\S+\s+(?P<mac>\S+)\s+(?P<interface>\S+)",
        re.MULTILINE,
    )

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        if vrf:
            s = self.cli(f"show ip arp vrf {vrf} | no-more")
        else:
            try:
                s = self.cli("show ip arp all | no-more")
            except self.CLISyntaxError:
                s = self.cli("show ip arp vrf all | no-more")

        r = []
        for match in self.rx_line.finditer(s):
            mac = match.group("mac")
            if mac.lower() == "incomplete":
                r.append({"ip": match.group("ip"), "mac": None, "interface": None})
            else:
                r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
