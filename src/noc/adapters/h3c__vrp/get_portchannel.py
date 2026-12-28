# ---------------------------------------------------------------------
# H3C.VRP.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# PYTHON modules
# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import H3CVRPProfile


class Script(BaseGetPortchannel[H3CVRPProfile]):
    name = "H3C.VRP.get_portchannel"

    rx_po_members = re.compile(
        r"^(?P<interface>\S+):\s*\n"
        r"^Aggregation Interface: (?P<agg_interface>\S+)\n"
        r"^(?P<is_dynamic>Local:)?",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r, s = [], ""
        try:
            s = self.cli("display link-aggregation member-port")
            if "No link-aggregation" in r or "No link aggregation" in r:
                return []
        except self.CLISyntaxError:
            return []

        for match in self.rx_po_members.finditer(s):
            found = False
            for i in r:
                if i["interface"] == match.group("agg_interface"):
                    i["members"].append(match.group("interface"))
                    found = True
                    break
            if not found:
                r.append(
                    {
                        "interface": match.group("agg_interface"),
                        "type": "L" if match.group("is_dynamic") else "S",
                        "members": [match.group("interface")],
                    }
                )
        return r
