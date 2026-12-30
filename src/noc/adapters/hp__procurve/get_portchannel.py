# ---------------------------------------------------------------------
# HP.ProCurve.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import HPProCurveProfile


class Script(BaseGetPortchannel[HPProCurveProfile]):
    name = "HP.ProCurve.get_portchannel"

    rx_trunk = re.compile(
        r"^\s*(?P<port>\S+)\s+\|.+?\|\s+(?P<trunk>\S+)\s+(?P<type>(\S+)?$)", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        # Get trunks
        trunks = {}
        trunk_types = {}
        for port, trunk, type, pad in self.rx_trunk.findall(self.cli("show trunks")):
            if trunk == "Group":
                continue
            if trunk not in trunks:
                trunks[trunk] = []
                trunk_types[trunk] = type
            trunks[trunk].append(port)
        # Build result
        r.extend(
            {
                "interface": trunk,
                "members": trunks[trunk],
                "type": "L" if trunk_types[trunk].lower() == "lacp" else "S",
            }
            for trunk in trunks
        )
        return cast("list[GetPortchannelItem]", r)
