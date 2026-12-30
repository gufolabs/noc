# ---------------------------------------------------------------------
# Huawei.MA5600T.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import HuaweiMA5600TProfile


class Script(BaseGetPortchannel[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_portchannel"

    rx_id = re.compile(r"^\s+(?P<id>\d+)\s+\d+", re.MULTILINE)
    rx_iface = re.compile(r"^\s+(?:Master|Sub) Port: (?P<port>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs) -> list[GetPortchannelItem]:
        r = []
        try:
            # On version V800R013 command return otput after empty result
            s = self.cli("display lacp link-aggregation summary", allow_empty_response=False)
        except self.CLISyntaxError:
            return []
        for match in self.rx_id.finditer(s):
            lid = match.group("id")
            c = self.cli(f"display lacp link-aggregation verbose {lid}")
            iface = {"interface": lid, "type": "L", "members": []}
            for match1 in self.rx_iface.finditer(c):
                iface["members"].append(match1.group("port"))
            r.append(iface)
        return cast("list[GetPortchannelItem]", r)
