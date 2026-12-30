# ---------------------------------------------------------------------
# Eltex.PON.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import EltexPONProfile


class Script(BaseGetVlans[EltexPONProfile]):
    name = "Eltex.PON.get_vlans"

    rx_vlan = re.compile(r"^(?P<vlan>\d+)\s+(?P<name>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        # Try snmp first
        if self.has_snmp():
            with suppress(TimeoutError):
                r.extend(
                    {"vlan_id": vlan, "name": name}
                    for vlan, name in self.snmp.join_tables(
                        "1.3.6.1.2.1.17.7.1.4.3.1.5", "1.3.6.1.2.1.17.7.1.4.3.1.1"
                    )
                )
                return cast("list[GetVlansItem]", r)

        # Fallback to CLI
        with self.profile.switch(self):
            r.extend(
                {"vlan_id": int(match.group("vlan")), "name": match.group("name")}
                for match in self.rx_vlan.finditer(self.cli("show vlan\r"))
            )
        return cast("list[GetVlansItem]", r)
