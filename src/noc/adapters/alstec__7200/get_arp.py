# ---------------------------------------------------------------------
# Alstec.7200.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import Alstec7200Profile


class Script(BaseGetARP[Alstec7200Profile]):
    name = "Alstec.7200.get_arp"

    rx_line = re.compile(
        r"^(?P<mac>\S+)\s+(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<interface>\S+)\s*",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("show arp switch")):
            if (interface is not None) and (interface != match.group("interface")):
                continue
            r.append(match.groupdict())
        """
        cards = self.profile.fill_cards(self)
        for c in cards:
            if c["s"]:
                self.cli("join 0/%s" % c["n"])
                for match in self.rx_line.finditer(self.cli("show arp switch")):
                    mac = match.group("mac")
                    ip = match.group("ip")
                    found = False
                    for i in r:
                        if (i["ip"] == ip) and (i["mac"] == mac):
                            found = True
                            break
                    if not found:
                        r += [{
                            "mac": mac,
                            "ip": ip,
                            "interface": "1/%s" % match.group("interface")
                        }]
                self.cli("quit")
        """
        return cast("list[GetARPItem]", r)
