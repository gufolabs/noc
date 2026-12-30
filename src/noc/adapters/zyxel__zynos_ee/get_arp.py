# ---------------------------------------------------------------------
# Zyxel.ZyNOS_EE.get_arp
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

from .profile import ZyxelZyNOSEEProfile


class Script(BaseGetARP[ZyxelZyNOSEEProfile]):
    name = "Zyxel.ZyNOS_EE.get_arp"

    rx_arp = re.compile(
        r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+\S+\s+\d+\s+(?P<mac>\S+)\s+\d+\s+(?P<interface>\S+)",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                mac_ip = {}
                for mac, ip in self.snmp.join_tables(
                    "1.3.6.1.2.1.4.22.1.2", "1.3.6.1.2.1.4.22.1.3", cached=True
                ):  # IP-MIB
                    mac = ":".join(f"{ord(c):02x}" for c in mac)
                    ip = [f"{ord(c):02x}" for c in ip]
                    mac_ip[mac] = ".".join(str(int(c, 16)) for c in ip)
                for i, mac in self.snmp.join_tables(
                    "1.3.6.1.2.1.4.22.1.1", "1.3.6.1.2.1.4.22.1.2", cached=True
                ):  # IP-MIB
                    mac = ":".join(f"{ord(c):02x}" for c in mac)
                    interface = self.snmp.get(
                        "1.3.6.1.2.1.2.2.1.1." + str(i), cached=True
                    )  # IF-MIB
                    with suppress(KeyError):
                        r.append({"ip": mac_ip[mac], "mac": mac, "interface": interface})
                return cast("list[GetARPItem]", r)

        # Fallback to CLI
        arp = self.cli("ip arp status")
        r.extend(
            {
                "ip": match.group("ip"),
                "mac": match.group("mac"),
                "interface": match.group("interface"),
            }
            for match in self.rx_arp.finditer(arp)
        )
        return cast("list[GetARPItem]", r)
