# ---------------------------------------------------------------------
# Eltex.MA4000.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import EltexMA4000Profile


class Script(BaseGetPortchannel[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_portchannel"

    rx_cg = re.compile(
        r"^Channel group \d+\s*\n^\s*Mode: (?P<mode>\S+)\s*\n^(?P<members>.+)\s*\n",
        re.MULTILINE | re.DOTALL,
    )
    rx_iface = re.compile(r"^\s*Port\s*(?P<ifname>.+):", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        for cg in range(1, 9):
            c = self.cli(f"show channel-group summary {cg}")
            match = self.rx_cg.search(c)
            if match:
                r.append(
                    {
                        "interface": f"port-channel {cg}",
                        "type": "L" if match.group("mode") == "LACP" else "S",
                        "members": self.rx_iface.findall(match.group("members")),
                    }
                )
        return cast("list[GetPortchannelItem]", r)
