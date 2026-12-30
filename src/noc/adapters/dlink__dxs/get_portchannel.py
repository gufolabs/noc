# ---------------------------------------------------------------------
# DLink.DxS.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import DLinkDxSProfile


class Script(BaseGetPortchannel[DLinkDxSProfile]):
    name = "DLink.DxS.get_portchannel"
    rx_trunk = re.compile(
        r"Group ID\s+:\s+(?P<trunk>\d+).+?Type\s+:\s+(?P<type>\S+).+?Member Port\s+:\s+(?P<members>\S+).+?Status\s+:\s+(?P<status>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        try:
            t = self.cli("show link_aggregation")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return cast(
            "list[GetPortchannelItem]",
            [
                {
                    "interface": f"T{match.group('trunk')}",
                    "members": self.expand_interface_range(match.group("members")),
                    "type": "L" if match.group("type").lower() == "lacp" else "S",
                }
                for match in self.rx_trunk.finditer(t)
            ],
        )
