# ---------------------------------------------------------------------
# EdgeCore.ES.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import EdgeCoreESProfile


class Script(BaseGetPortchannel[EdgeCoreESProfile]):
    name = "EdgeCore.ES.get_portchannel"
    cache = True

    rx_chan_line_3526 = re.compile(
        r"Information of (?P<interface>Trunk \d+).*?Member Ports(|\s+): (?P<members_str>[^\n]+)",
        re.IGNORECASE | re.DOTALL | re.MULTILINE,
    )
    rx_chan_line_4626 = re.compile(
        r"Port-group number : (?P<number>\d+)", re.IGNORECASE | re.MULTILINE
    )
    rx_memb_line_4626 = re.compile(
        r"\n\d+\s+(?P<member>\S+)\s+(?P<mode>[^\n]+)", re.IGNORECASE | re.DOTALL | re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem]:
        if self.is_platform_4626:
            channels = self.cli("show port-group brief")
            r = []
            for match in self.rx_chan_line_4626.finditer(channels):
                details = self.cli(f"show port-group {match.group('number')} port-channel")
                r.append(
                    {
                        "interface": "Port-Channel" + match.group("number"),
                        "members": [
                            memb.group("member")
                            for memb in self.rx_memb_line_4626.finditer(details)
                        ],
                        "type": "S",  # <!> TODO: port-channel type detection
                    }
                )
            return cast("list[GetPortchannelItem]", r)
        if self.is_platform_3510 or self.is_platform_46 or self.is_platform_ecs4100:
            status = self.cli("show interface status", cached=True)
            r = []
            for match in self.rx_chan_line_3526.finditer(status):
                members = match.group("members_str").strip().rstrip(",").replace("Eth", "Eth ")
                r.append(
                    {
                        "interface": match.group("interface"),
                        "members": members.split(", "),
                        "type": "S",
                    }
                )
            return cast("list[GetPortchannelItem]", r)
        raise self.NotSupportedError
