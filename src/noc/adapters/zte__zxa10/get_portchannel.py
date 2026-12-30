# ---------------------------------------------------------------------
# ZTE.ZXA10.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import ZTEZXA10Profile


class Script(BaseGetPortchannel[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_portchannel"

    rx_num = re.compile(r"^(\d+)", re.MULTILINE)
    rx_iface = re.compile(
        r"^(x?gei[\_\-]\d+/\d+/\d+)(?:\[[SA\* ]+\])?\s+(?:active|inactive)",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        try:
            s = self.cli("show lacp internal")
        except self.CLISyntaxError:
            return []
        for i in s.split("Smartgroup:"):
            if not self.rx_num.search(i):
                continue
            iface = "smartgroup" + self.ensure_search(self.rx_num, i)[0]
            iface = {"interface": iface, "type": "L", "members": []}
            iface["members"] = self.rx_iface.findall(i)
            r.append(iface)
        return cast("list[GetPortchannelItem]", r)
