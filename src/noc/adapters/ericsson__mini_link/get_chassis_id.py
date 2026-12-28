# ---------------------------------------------------------------------
# Ericsson.MINI_LINK.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import EricssonMINILINKProfile


class Script(BaseGetChassisID[EricssonMINILINKProfile]):
    name = "Ericsson.MINI_LINK.get_chassis_id"

    rx_mac_begin = re.compile(r"Primary/First MAC Address:\s+(?P<mac>\S+)")
    rx_mac_end = re.compile(r"Last MAC Address:\s+(?P<mac>\S+)")

    def execute(self, **kwargs: Any):
        r = []
        for i in [0, 1, 2, 3]:  # XXX: need more examples
            c = self.cli_clean(f"show board 1/{i}")
            if "No board in slot" in c:
                continue
            match1 = self.ensure_search(self.rx_mac_begin, c)
            match2 = self.ensure_search(self.rx_mac_end, c)
            r.append(
                {"first_chassis_mac": match1.group("mac"), "last_chassis_mac": match2.group("mac")}
            )
        return r
