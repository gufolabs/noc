# ---------------------------------------------------------------------
# Qtech.QSW8200.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import QtechQSW8200Profile


class Script(BaseGetPortchannel[QtechQSW8200Profile]):
    name = "Qtech.QSW8200.get_portchannel"
    cache = True

    rx_item = re.compile(
        r"^Group (?P<portgroup>\d+) information:\s*\n"
        r"^Mode\s*:\s*(?P<mode>\S+).+\n"
        r"^MinLinks\s*:.+\n"
        r"^UpLinks\s* :.+\n"
        r"^Member Port:(?P<members>.+)\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        cmd = self.cli("show port-channel", cached=True)
        for match in self.rx_item.finditer(cmd):
            members = match.group("members").split()
            r.append(
                {
                    "interface": f"port-channel{match.group('portgroup')}",
                    "members": members,
                    "type": "L" if match.group("mode") == "Lacp" else "S",
                }
            )
        return cast("list[GetPortchannelItem]", r)
