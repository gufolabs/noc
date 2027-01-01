# ---------------------------------------------------------------------
# DLink.DGS3100.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import DLinkDGS3100Profile


class Script(BaseGetVlans[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_vlans"
    rx_vlan = re.compile(
        r"^\s*VID\s+:\s+(?P<vlanid>\S+).+VLAN Name\s+:\s+(?P<vlanname>\S+)$", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vlanid")), "name": match.group("vlanname")}
                for match in self.rx_vlan.finditer(self.cli("show vlan"))
            ],
        )
