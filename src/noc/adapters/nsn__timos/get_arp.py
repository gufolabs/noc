# ----------------------------------------------------------------------
# NSN.TIMOS.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import NSNTIMOSProfile


class Script(BaseGetARP[NSNTIMOSProfile]):
    name = "NSN.TIMOS.get_arp"
    rx_line = re.compile(
        r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+\d+\S+\s+\S+\s+(?P<iface>.+)$"
    )
    rx_vrfs = re.compile(r"^(\d+)\s+VPRN\s+Up\s+Up", re.MULTILINE)

    def execute_cli(self, vrf=None, **kwargs: Any) -> list[GetARPItem]:
        if vrf:
            s = self.cli(f"show router {vrf} arp")
        else:
            s = self.cli("show service service-using vprn")
            vrfs = self.rx_vrfs.findall(s)
            s = self.cli("show router arp")
            for vrf in vrfs:
                s += self.cli(f"show router {vrf} arp")
        r = []
        for l in s.split("\n"):
            match = self.rx_line.match(l.strip())
            if not match:
                continue
            mac = match.group("mac")
            if mac == "":
                r.append({"ip": match.group("ip"), "mac": None, "interface": None})
            else:
                r.append(
                    {
                        "ip": match.group("ip"),
                        "mac": match.group("mac"),
                        "interface": match.group("iface"),
                    }
                )
        return cast("list[GetARPItem]", r)
