# ---------------------------------------------------------------------
# Brocade.IronWare.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import BrocadeIronWareProfile


class Script(BaseGetPortchannel[BrocadeIronWareProfile]):
    name = "Brocade.IronWare.get_portchannel"

    rx_trunk = re.compile(
        r"Trunk\sID\:\s(\d+)\nType:\s(\S+)\n.*\n.*\n.*\nPorts((\s+\d\/\d)+)", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        # Get trunks
        st = self.cli("show trunk")
        r.extend(
            {"interface": trunk[0], "members": trunk[2].split(), "type": trunk[1]}
            for trunk in self.rx_trunk.findall(st)
        )
        return cast("list[GetPortchannelItem]", r)
