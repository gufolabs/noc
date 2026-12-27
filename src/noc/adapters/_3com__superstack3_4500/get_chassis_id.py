# ----------------------------------------------------------------------
# 3Com.SuperStack3_4500.get_chassis_id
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

from .profile import _3ComSuperStack34500Profile


class Script(BaseGetChassisID[_3ComSuperStack34500Profile]):
    name = "3Com.SuperStack3_4500.get_chassis_id"
    cache = True

    rx_mac = re.compile(
        r"(?:Hardware address is|First mac address\s+:|MAC_ADDRESS\s+:|Hardware Address:) "
        r"(?P<mac>\S+)\s*$",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any):
        macs = []
        with suppress(self.CLISyntaxError):
            v = self.cli("display device manuinfo", cached=True)
            match = self.rx_mac.search(v)
            if match:
                macs.append(match.group("mac"))
        v = self.cli("display interface", cached=True)
        for match in self.rx_mac.finditer(v):
            if match.group("mac") not in macs:
                macs.append(match.group("mac"))
        macs.sort()
        return [
            {"first_chassis_mac": f, "last_chassis_mac": t} for f, t in self.macs_to_ranges(macs)
        ]
