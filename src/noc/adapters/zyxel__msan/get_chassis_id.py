# ---------------------------------------------------------------------
# Zyxel.MSAN.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ZyxelMSANProfile


class Script(BaseGetChassisID[ZyxelMSANProfile]):
    name = "Zyxel.MSAN.get_chassis_id"
    cache = True

    rx_mac1 = re.compile(r"^\s*\S+ mac\s*: (?P<mac>\S+)\s*\n", re.MULTILINE)
    rx_mac2 = re.compile(r"^\s*mac address\s*: (?P<mac>\S+)\s*\n", re.MULTILINE | re.IGNORECASE)
    rx_mac3 = re.compile(r"^bridge id\s+: \d+\-(?P<mac>\S+)\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any):
        r = []
        for i in range(1, 19):
            try:
                v = self.cli(f"lcman show {i}")
                r.extend(
                    {
                        "first_chassis_mac": match.group("mac"),
                        "last_chassis_mac": match.group("mac"),
                    }
                    for match in self.rx_mac1.finditer(v)
                )
                r.extend(
                    {
                        "first_chassis_mac": match.group("mac"),
                        "last_chassis_mac": match.group("mac"),
                    }
                    for match in self.rx_mac2.finditer(v)
                )
            except self.CLISyntaxError:
                break
        if not r:
            match = self.rx_mac2.search(self.cli("sys info show", cached=True))
            if match:
                return [
                    {
                        "first_chassis_mac": match.group("mac"),
                        "last_chassis_mac": match.group("mac"),
                    }
                ]
            match = self.ensure_search(self.rx_mac3, self.cli("statistics rstp"))
            return [
                {"first_chassis_mac": match.group("mac"), "last_chassis_mac": match.group("mac")}
            ]
        return r
