# ---------------------------------------------------------------------
# Juniper.JUNOS.get_ipv6_neighbor
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_ipv6_neighbor import BaseGetIPv6Neighbor, GetIPv6NeighborItem

from .profile import JuniperJUNOSProfile


class Script(BaseGetIPv6Neighbor[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_ipv6_neighbor"

    rx_line = re.compile(
        r"^(?P<ip>[0-9a-f:]+)\s+"
        r"(?P<mac>[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:[0-9a-f]{2}:"
        r"[0-9a-f]{2}:[0-9a-f]{2})\s+"
        r"(?P<state>\S+)\s+\S+\s+\S+\s+\S+\s+(?P<interface>\S+)\s*$"
    )

    def execute(self, vrf=None, **kwargs: Any) -> list[GetIPv6NeighborItem]:
        cmd = "show ipv6 neighbor"
        return cast("list[GetIPv6NeighborItem]", self.cli(cmd, list_re=self.rx_line))
