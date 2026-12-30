# ---------------------------------------------------------------------
# Qtech.QSW.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import QtechQSW2800Profile


class Script(BaseGetPortchannel[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_portchannel"
    cache = True

    rx_portgroup = re.compile(
        r"^(?P<pc>\d+)\s+(?P<mode>\S+)\s+(?:\S+\s+)?\S+\s+\S+\s*\n", re.MULTILINE
    )
    rx_interface = re.compile(
        r"^\s+(?P<interface>\S+) is LAG member port, LAG port:(?P<pc>\S+)", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r: list[dict[str, Any]] = []

        cmd = self.cli("show port-group brief", cached=True)
        r.extend(
            {
                "interface": f"Port-Channel{match.group('pc')}",
                "members": [],
                "type": "L" if match.group("mode").lower() != "on" else "S",
            }
            for match in self.rx_portgroup.finditer(cmd)
        )

        cmd = self.cli("show interface | include LAG", cached=True)
        for match in self.rx_interface.finditer(cmd):
            for pc in r:
                if pc["interface"] == match.group("pc"):
                    pc["members"].append(match.group("interface"))

        return cast("list[GetPortchannelItem]", r)
