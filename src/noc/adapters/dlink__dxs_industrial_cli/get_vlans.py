# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetVlans[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_vlans"

    rx_vlan = re.compile(
        r"^\s*VLAN (?P<vlan_id>\d+)\s*\n^\s*Name\s*:\s+(?P<name>\S+)\s*\n", re.MULTILINE
    )

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        v = self.cli("show vlan", cached=True)
        r.extend(match.groupdict() for match in self.rx_vlan.finditer(v))
        return cast("list[GetVlansItem]", r)
