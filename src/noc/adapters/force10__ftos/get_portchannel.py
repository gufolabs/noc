# ---------------------------------------------------------------------
# Force10.FTOS.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import Force10FTOSProfile


class Script(BaseGetPortchannel[Force10FTOSProfile]):
    name = "Force10.FTOS.get_portchannel"

    rx_first = re.compile(
        r"^\s*(?P<lacp>L?)\s+(?P<port>\d+)\s+\S+\s+(?:up|down)\s+\S+\s+(?P<interface>\S+\s+\S+)\s+\((Up|Down)\)\s*\*?$"
    )
    rx_next = re.compile(r"^\s+(?P<interface>\S+\s+\S+)\s+\((Up|Down)\)\s*\*?$")

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r: list[dict[str, Any]] = []
        try:
            v = self.cli("show interface port-channel brief")
        except self.CLIOperationError:
            return []
        for l in v.splitlines():
            match = self.rx_first.match(l)
            if match:
                r.append(
                    {
                        "interface": f"Po {match.group('port')}",
                        "type": "L" if match.group("lacp") == "L" else "S",
                        "members": [match.group("interface")],
                    }
                )
                continue
            match = self.rx_next.match(l)
            if match:
                r[-1]["members"].append(match.group("interface"))
                continue
        return cast("list[GetPortchannelItem]", r)
