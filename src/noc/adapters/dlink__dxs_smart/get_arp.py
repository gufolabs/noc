# ---------------------------------------------------------------------
# DLink.DxS_Smart.get_arp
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

from .profile import DLinkDxSSmartProfile


class Script(BaseGetARP[DLinkDxSSmartProfile]):
    name = "DLink.DxS_Smart.get_arp"
    cache = True
    rx_line = re.compile(
        r"(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+(?P<mac>\S+)\s+"
        r"ARPA\s+(?P<interface>\S+)\s+\S+",
        re.MULTILINE,
    )
    rx_line1 = re.compile(
        r"^(?P<interface>\S+)\s+(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+"
        r"(?P<mac>\S+)\s+(?:Static|Dynamic)",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        if self.has_snmp():
            with suppress(TimeoutError):
                mac_ip = {}
                for mac, ip in self.snmp.join_tables(
                    "1.3.6.1.2.1.4.22.1.2", "1.3.6.1.2.1.4.22.1.3", cached=True
                ):  # IP-MIB
                    mac = ":".join(f"{ord(c):02x}" for c in mac)
                    # ip = ["%02x" % ord(c) for c in ip]
                    # mac_ip[mac] = ".".join(str(int(c, 16)) for c in ip)
                    mac_ip[mac] = ip
                for i, mac in self.snmp.join_tables(
                    "1.3.6.1.2.1.4.22.1.1", "1.3.6.1.2.1.4.22.1.2", cached=True
                ):  # IP-MIB
                    mac = ":".join(f"{ord(c):02x}" for c in mac)
                    interface = self.snmp.get(
                        "1.3.6.1.2.1.2.2.1.1." + str(i), cached=True
                    )  # IF-MIB
                    with suppress(KeyError):
                        r.append({"ip": mac_ip[mac], "mac": mac, "interface": interface})

        # Fallback to CLI
        r = []
        with suppress(self.CLISyntaxError):
            s = self.cli("debug info")
            for match in self.rx_line.finditer(s):
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "interface": match.group("interface"),
                    }
                )
            return cast("list[GetARPItem]", r)
        s = self.cli("show arpentry")
        for match in self.rx_line1.finditer(s):
            if match.group("mac") != "ff:ff:ff:ff:ff:ff":
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "interface": match.group("interface"),
                    }
                )
        return cast("list[GetARPItem]", r)
