# ---------------------------------------------------------------------
# Iskratel.ESCOM.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem
from noc.core.text import parse_table

from .profile import IskratelESCOMProfile


class Script(BaseGetPortchannel[IskratelESCOMProfile]):
    name = "Iskratel.ESCOM.get_portchannel"
    cache = True

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        if not self.is_escom_l:
            self.logger.info("ESCOM L only supported Aggregator Group")
            return []
        r = []
        try:
            v = self.cli("show aggregator-group summary", cached=True)
        except self.CLISyntaxError:
            return []
        for group, po, ports in parse_table(v):
            r.append(
                {
                    "interface": po.split("(")[0].strip(),
                    "members": [ll.split("(", 1)[0].strip() for ll in ports.split(",")],
                    "type": "L",
                }
            )
        return cast("list[GetPortchannelItem]", r)
