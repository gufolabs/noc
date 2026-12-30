# ---------------------------------------------------------------------
# Cisco.IOSXR.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import CiscoIOSXRProfile


class Script(BaseGetARP[CiscoIOSXRProfile]):
    name = "Cisco.IOSXR.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\S+)\s+\S+\s+"
        r"(?P<mac>[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4})\s+"
        r"(?:Dynamic|DHCP|Interface|Probe|Standby)\s+"
        r"ARPA\s+(?P<interface>\S+)",
        re.MULTILINE,
    )

    def execute(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        if vrf:
            try:
                s = self.cli(f"show arp vrf {vrf}")
            except self.CLISyntaxError:
                s = self.cli(f"show arp table {vrf}")
        else:
            s = self.cli("show arp")
        r = {}  # ip -> (mac, interface)
        for l in s.split("\n"):
            match = self.rx_line.match(l.strip())
            if not match:
                continue
            r[match.group("ip")] = (match.group("mac"), match.group("interface"))
        return cast(
            "list[GetARPItem]", [{"ip": k, "mac": r[k][0], "interface": r[k][1]} for k in r]
        )
