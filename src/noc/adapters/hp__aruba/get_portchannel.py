# ---------------------------------------------------------------------
# HP.Aruba.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem
from noc.core.text import parse_kv

from .profile import HPArubaProfile


class Script(BaseGetPortchannel[HPArubaProfile]):
    name = "HP.Aruba.get_portchannel"

    rx_lag_splitter = re.compile(
        r"^Aggregate (?P<lag>lag\d+) is (?P<status>down|up)\s*", re.MULTILINE
    )

    parse_kv_map = {
        "aggregated-interfaces": "port",
        "aggregate mode": "mode",
    }

    def execute_cli(self, **kwargs) -> list[GetPortchannelItem]:
        r = []
        v = self.cli("show lag")
        prev = None
        for match in self.rx_lag_splitter.finditer(v):
            if not prev:
                prev = match
                continue
            ll = parse_kv(self.parse_kv_map, v[prev.start() : match.end()])
            r.append(
                {
                    "interface": prev.group("lag"),
                    "members": ll["port"].split(),
                    "type": "L" if ll["mode"] == "active" else "S",
                }
            )
            prev = match

        return cast("list[GetPortchannelItem]", r)
