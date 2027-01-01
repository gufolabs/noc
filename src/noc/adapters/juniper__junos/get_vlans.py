# ---------------------------------------------------------------------
# Juniper.JUNOS.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import JuniperJUNOSProfile


class Script(BaseGetVlans[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_vlans"

    rx_vlan_line = re.compile(
        r"^((?P<routing_instance>\S+)\s+)?(?P<name>\S+)\s+(?P<vlan_id>[1-9]\d*)\s+", re.MULTILINE
    )

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        if not self.is_switch or not self.profile.command_exist(self, "vlans"):
            return []
        r = []
        v = self.cli("show vlans brief")
        r.extend(match.groupdict() for match in self.rx_vlan_line.finditer(v))
        return cast("list[GetVlansItem]", r)
