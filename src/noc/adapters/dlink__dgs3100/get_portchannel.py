# ---------------------------------------------------------------------
# DLink.DGS3100.get_portchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_portchannel import BaseGetPortchannel, GetPortchannelItem

from .profile import DLinkDGS3100Profile


class Script(BaseGetPortchannel[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_portchannel"
    rx_trunk = re.compile(
        r"Group ID\s+:\s+(?P<trunk>\d+)\n"
        r"Member Port\s+:\s*(?P<members>\S+)?\n"
        r"Active Port\s+:\s*(?P<active>\S+)?\n"
        r"Status\s+:\s+(?P<status>\S+)\s+",
        re.MULTILINE | re.DOTALL,
    )
    rx_type = re.compile(
        r"create link_aggregation group_id (?P<group_id>\d+) type (?P<type>\S+)\s+",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem]:
        try:
            c = self.cli("show link_aggregation")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        r = [
            {
                "interface": f"ch{match.group('trunk')}",
                "members": self.expand_interface_range(
                    self.profile.open_brackets(match.group("members"))
                ),
                "type": "S",
            }
            for match in self.rx_trunk.finditer(c)
            if match.group("status").lower() == "enable" and match.group("members") is not None
        ]
        if len(r) > 0:
            with suppress(self.CLISyntaxError):
                t = self.cli("show config running")
                for match in self.rx_type.finditer(t):
                    if match.group("type") == "lacp":
                        for i in r:
                            if i["interface"] == "ch" + match.group("group_id"):
                                i["type"] = "L"

        return cast("list[GetPortchannelItem]", r)
