# ---------------------------------------------------------------------
# Planet.WGSD.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import PlanetWGSDProfile


class Script(BaseGetARP[PlanetWGSDProfile]):
    name = "Planet.WGSD.get_arp"
    cache = True

    rx_line = re.compile(
        r"^vlan\s+(?P<interface>\d+)\s+(?P<ip>\S+)\s+(?P<mac>\S+)\s+(dynamic|static)\s*$",
        re.MULTILINE,
    )

    def execute_snmp(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for v in self.snmp.get_tables(
            ["1.3.6.1.2.1.4.22.1.1", "1.3.6.1.2.1.4.22.1.2", "1.3.6.1.2.1.4.22.1.3"], bulk=True
        ):
            iface = self.snmp.get(
                f"1.3.6.1.2.1.31.1.1.1.1.{int(v[1])}", cached=True
            )  # Vlan ID, not interface name!
            mac = ":".join(f"{ord(c):02x}" for c in v[2])
            r.append({"ip": v[3], "mac": mac, "interface": iface})
        return cast("list[GetARPItem]", r)

    def execute_cli(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        # Fallback to CLI
        for match in self.rx_line.finditer(self.cli("show arp", cached=True)):
            mac = match.group("mac")
            if mac.lower() == "incomplete":
                r.append({"ip": match.group("ip"), "mac": None, "interface": None})
            else:
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "interface": match.group("interface"),
                    }
                )
        return cast("list[GetARPItem]", r)
