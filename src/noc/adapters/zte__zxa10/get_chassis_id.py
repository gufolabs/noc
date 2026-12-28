# ---------------------------------------------------------------------
# ZTE.ZXA10.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ZTEZXA10Profile


class Script(BaseGetChassisID[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_chassis_id"
    cache = True

    rx_mac = re.compile(
        r"^\s*(?:out|in)band mac: (?P<inmac>\S+)\s*\n"
        r"^\s*(?:outband|base) mac\s*: (?P<outmac>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any):
        macs = []
        v = self.cli("show mac system", cached=True)
        match = self.ensure_search(self.rx_mac, v)
        macs = sorted([match.group("inmac"), match.group("outmac")])
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
