# ---------------------------------------------------------------------
# Ericsson.MINI_LINK.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import EricssonMINILINKProfile


class Script(BaseGetVlans[EricssonMINILINKProfile]):
    name = "Ericsson.MINI_LINK.get_vlans"

    rx_vlan = re.compile(r"^vlan (?P<vlan_id>\d+)\s*\n^ name (?P<name>\S+)\s*\n", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return cast(
            "list[GetVlansItem]",
            [
                match.groupdict()
                for match in self.rx_vlan.finditer(str(self.cli_clean("show vlan")))  # ty: ignore[missing-attribute]
            ],
        )
