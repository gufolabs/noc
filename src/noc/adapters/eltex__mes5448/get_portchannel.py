# ---------------------------------------------------------------------
# Eltex.MES5448.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem
from noc.core.text import parse_table

from .profile import EltexMES5448Profile


class Script(BaseGetPortchannel[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_portchannel"

    TYPES = {"Dyn.": "L", "Stat": "S"}

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        interface: dict[str, Any] = {}
        for i in parse_table(self.cli("show port-channel all")):
            if i[3] == "Up":
                if interface:
                    r.append(interface)
                interface = {"interface": i[0], "type": self.TYPES[i[5]], "members": [i[6]]}
            elif not i[1] and i[6] and interface:
                interface["members"].append(i[6])
        if interface:
            r.append(interface)
        return cast("list[GetPortchannelItem]", r)
