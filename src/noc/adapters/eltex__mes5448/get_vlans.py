# ---------------------------------------------------------------------
# Eltex.MES5448.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import EltexMES5448Profile


class Script(BaseGetVlans[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        # Try snmp first
        if self.has_snmp():
            with suppress(TimeoutError):
                r.extend(
                    {"vlan_id": vlan, "name": name}
                    for vlan, name in self.snmp.join_tables(
                        "1.3.6.1.2.1.17.7.1.4.2.1.3", "1.3.6.1.2.1.17.7.1.4.3.1.1"
                    )
                )
                return cast("list[GetVlansItem]", r)

        # Fallback to CLI
        r.extend({"vlan_id": int(i[0]), "name": i[1]} for i in parse_table(self.cli("show vlan")))
        return cast("list[GetVlansItem]", r)
