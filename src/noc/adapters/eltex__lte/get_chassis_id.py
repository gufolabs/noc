# ---------------------------------------------------------------------
# Eltex.LTE.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import EltexLTEProfile


class Script(BaseGetChassisID[EltexLTEProfile]):
    name = "Eltex.LTE.get_chassis_id"
    cache = True

    rx_mac1 = re.compile(r"MAC address:\s*\n^\s+(?P<mac>\S+)", re.MULTILINE)
    rx_mac2 = re.compile(r"^Port \d+ MAC address: (?P<mac>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any):
        macs = []
        with self.profile.switch(self), suppress(self.CLISyntaxError):
            cmd = self.cli("show version")
            match = self.rx_mac1.search(cmd)
            if match:
                macs.append(match.group("mac"))
            cmd = self.cli("show interfaces mac-address")
            macs += self.rx_mac2.findall(cmd)
        if not macs:
            mac_table = self.scripts.get_mac_address_table()
            for m in mac_table:
                if m["type"] == "C":
                    macs.append(m["mac"])
        macs.sort()
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
