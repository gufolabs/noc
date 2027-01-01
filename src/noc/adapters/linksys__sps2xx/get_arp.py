# ---------------------------------------------------------------------
# Linksys.SPS2xx.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import LinksysSPS2xxProfile


class Script(BaseGetARP[LinksysSPS2xxProfile]):
    name = "Linksys.SPS2xx.get_arp"
    cache = True

    rx_line = re.compile(
        r"^vlan\s+\d+\s+(?P<interface>\S+)\s+(?P<ip>\S+)\s+(?P<mac>\S+)\s+\S+", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                for v in self.snmp.get_tables(
                    ["1.3.6.1.2.1.4.22.1.1", "1.3.6.1.2.1.4.22.1.2", "1.3.6.1.2.1.4.22.1.3"]
                ):
                    iface = self.snmp.get(
                        "1.3.6.1.2.1.31.1.1.1.1." + str(v[1]), cached=True
                    )  # IF-MIB
                    mac = ":".join(f"{ord(c):02x}" for c in v[2])
                    ip = [f"{ord(c):02x}" for c in v[3]]
                    ip = ".".join(str(int(c, 16)) for c in ip)
                    r.append({"ip": ip, "mac": mac, "interface": iface})
                return cast("list[GetARPItem]", r)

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
