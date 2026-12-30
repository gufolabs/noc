# ----------------------------------------------------------------------
# Alcatel.AOS.get_portchannel
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import AlcatelAOSProfile


class Script(BaseGetPortchannel[AlcatelAOSProfile]):
    name = "Alcatel.AOS.get_portchannel"
    rx_line = re.compile(r"^\s+(?P<port>\d+)\s+(Static|Dynamic)", re.MULTILINE)
    rx_line1 = re.compile(r"\s+(?P<interface>\d+\/\d+)\s+\S+\s+", re.MULTILINE)
    rx_line2 = re.compile(
        r"^\s+(?P<interface>\d+\/\d+)\s+\S+\s+\d+\s+\S+\s+(?P<port>\d+)", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        data = self.cli("show linkagg")
        data1 = ""
        for match in self.rx_line.finditer(data):
            port = int(match.group("port"))
            members = []
            if self.is_version_gte_6_3_4:
                data1 = self.cli(f"show linkagg {int(port)} port")
                members.extend(
                    match1.group("interface") for match1 in self.rx_line1.finditer(data1)
                )
            else:
                if not data1:
                    data1 = self.cli("show linkagg port")
                members.extend(
                    match1.group("interface")
                    for match1 in self.rx_line2.finditer(data1)
                    if int(match1.group("port")) == port
                )
            r.append(
                {
                    "interface": f"{int(port)}",
                    "members": members,
                    # <!> TODO: port-channel type detection
                    "type": "L",
                }
            )
        return cast("list[GetPortchannelItem]", r)
