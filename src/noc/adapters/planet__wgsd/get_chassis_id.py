# ----------------------------------------------------------------------
# Planet.WGSD.get_chassis_id
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mac import MAC
from noc.core.mib import mib

from .profile import PlanetWGSDProfile


class Script(BaseGetChassisID[PlanetWGSDProfile]):
    name = "Planet.WGSD.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^System MAC Address:\s+(?P<mac>\S+)$", re.MULTILINE)
    rx_mac2 = re.compile(r"^OOB MAC Address:\s+(?P<mac>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any):
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                macs = set()
                for v in self.snmp.getnext(mib["IF-MIB::ifPhysAddress"]):
                    macs.add(int(MAC(v[1])))
                ranges = []
                for m in sorted(macs):
                    if not ranges or m - ranges[-1][1] != 1:
                        ranges.append([m, m])
                    else:
                        ranges[-1][1] = m
                return [{"first_chassis_mac": r[0], "last_chassis_mac": r[1]} for r in ranges]

        # Fallback to CLI
        match = self.rx_mac.search(self.cli("show system", cached=True))
        if match:
            mac_begin = match.group("mac")
            mac_end = match.group("mac")
        else:
            c = self.cli("show system unit 1", cached=True)
            match = self.ensure_search(self.rx_mac, c)
            mac_begin = match.group("mac")
            match = self.ensure_search(self.rx_mac2, c)
            mac_end = match.group("mac")
        return {"first_chassis_mac": mac_begin, "last_chassis_mac": mac_end}
