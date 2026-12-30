# ---------------------------------------------------------------------
# AlliedTelesis.AT9900.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import AlliedTelesisAT9900Profile


class Script(BaseGetVlans[AlliedTelesisAT9900Profile]):
    name = "AlliedTelesis.AT9900.get_vlans"
    rx_vlan = re.compile(r"Name \.+ (?P<vlanname>\S+)\n Identifier \.+ (?P<vlanid>\d+)\n")

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return cast(
            "list[GetVlansItem]",
            [
                {"vlan_id": int(match.group("vlanid")), "name": match.group("vlanname")}
                for match in self.rx_vlan.finditer(self.cli("show vlan"))
            ],
        )
