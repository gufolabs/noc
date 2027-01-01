# ---------------------------------------------------------------------
# Qtech.QSW.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import QtechQSWProfile


class Script(BaseGetARP[QtechQSWProfile]):
    name = "Qtech.QSW.get_arp"
    cache = True

    rx_line = re.compile(
        r"^(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+\d+\s+(?P<interface>\S+)\s+(?P<type>\S+)\s+(?P<status>\S+)",
        re.MULTILINE,
    )
    rx_line1 = re.compile(
        r"^(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+(?P<interface>\S+)\s+(?P<port>\S+)\s+(?P<flag>Dynamic|Static)\s+(?P<age>\d+)",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        # Try SNMP first
        """
        # Working but give interfase name "system"!!!

        if self.has_snmp():
            try:
                for v in self.snmp.get_tables(
                    ["1.3.6.1.2.1.4.22.1.1", "1.3.6.1.2.1.4.22.1.2",
                    "1.3.6.1.2.1.4.22.1.3"], bulk=True):
                    iface = self.snmp.get("1.3.6.1.2.1.31.1.1.1.1." + v[1],
                        cached=True)  # IF-MIB
                    mac = ":".join(["%02x" % ord(c) for c in v[2]])
                    ip = ["%02x" % ord(c) for c in v[3]]
                    ip = ".".join(str(int(c, 16)) for c in ip)
                    r.append({"ip": ip,
                            "mac": mac,
                            "interface": iface,
                            })
                return r
            except TimeoutError:
                pass
        """

        # Fallback to CLI
        try:
            v = self.cli("show arp all", cached=True)
            r.extend(
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
                for match in self.rx_line.finditer(v)
            )
        except self.CLISyntaxError:
            v = self.cli("show arp", cached=True)
            for match in self.rx_line1.finditer(v):
                mac = match.group("mac")
                if mac.lower() == "incomplete":
                    r.append({"ip": match.group("ip"), "mac": None, "interface": None})
                else:
                    r.append(
                        {
                            "ip": match.group("ip"),
                            "mac": match.group("mac"),
                            "interface": match.group("port"),
                        }
                    )
        return cast("list[GetARPItem]", r)
