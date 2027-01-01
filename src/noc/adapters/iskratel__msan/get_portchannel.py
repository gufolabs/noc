# ---------------------------------------------------------------------
# Iskratel.MSAN.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import IskratelMSANProfile


class Script(BaseGetPortchannel[IskratelMSANProfile]):
    name = "Iskratel.MSAN.get_portchannel"

    rx_p = re.compile(
        r"^(?P<iface>\d+/\d+).+?Static\s+(?P<port1>\d+/\d+).+?(?P<port2>\d+/\d+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        r = []
        try:
            c = self.cli("show port-channel all")
        except self.CLISyntaxError:
            return []
        r.extend(
            {
                "interface": match.group("iface"),
                "members": [match.group("port1"), match.group("port2")],
                "type": "S",
            }
            for match in self.rx_p.finditer(c)
        )
        return cast("list[GetPortchannelItem]", r)
