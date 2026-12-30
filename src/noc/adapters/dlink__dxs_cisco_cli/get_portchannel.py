# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetPortchannel[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_portchannel"
    rx_line = re.compile(
        r"^AggregatePort (?P<port>\d+)\s+(up|down)\s+\d+\s+\S+\s+\S+\s+\S+$", re.MULTILINE
    )
    rx_line1 = re.compile(
        r"^\s+(?P<interface>\S+\s*\d+\/\d+)\s+Link Status: (Down|Up)$", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        data = self.cli("show interfaces status | i AggregatePort")
        for match in self.rx_line.finditer(data):
            port = int(match.group("port"))
            members = []
            data1 = self.cli(f"show interfaces AggregatePort {int(port)} | i Link Status:")
            members.extend(match1.group("interface") for match1 in self.rx_line1.finditer(data1))
            r.append({"interface": f"Ag {int(port)}", "members": members, "type": "L"})
        return cast("list[GetPortchannelItem]", r)
