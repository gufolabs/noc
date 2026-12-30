# ---------------------------------------------------------------------
# HP.1905.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import HP1905Profile


class Script(BaseGetVlans[HP1905Profile]):
    name = "HP.1905.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        # Try snmp first
        if self.has_snmp():
            with suppress(TimeoutError):
                for vlan, name in self.snmp.join_tables(
                    "1.3.6.1.2.1.17.7.1.4.2.1.3", "1.3.6.1.2.1.17.7.1.4.3.1.1"
                ):
                    r.append({"vlan_id": vlan, "name": name})
                return cast("list[GetVlansItem]", r)

        # Fallback to CLI
        msg = "Not implemented"
        raise Exception(msg)
