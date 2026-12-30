# ---------------------------------------------------------------------
# HP.Comware.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import HPComwareProfile


class Script(BaseGetPortchannel[HPComwareProfile]):
    name = "HP.Comware.get_portchannel"

    rx_po_members = re.compile(
        r"^(?P<interface>\S+):\s*\n^Aggregation Interface: (?P<agg_interface>\S+)", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        try:
            v = self.cli("display link-aggregation member-port")
        except self.CLISyntaxError:
            try:
                v = self.cli("display link-aggregation verbose")
            except self.CLISyntaxError:
                v = ""
        r: list[dict[str, Any]] = []
        for match in self.rx_po_members.finditer(v):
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
                        "type": "L",
                        "members": [match.group("interface")],
                    }
                )
        return cast("list[GetPortchannelItem]", r)
