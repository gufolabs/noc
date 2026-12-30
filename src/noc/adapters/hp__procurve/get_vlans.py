# ---------------------------------------------------------------------
# HP.ProCurve.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem
from noc.core.text import parse_table

from .profile import HPProCurveProfile


class Script(BaseGetVlans[HPProCurveProfile]):
    name = "HP.ProCurve.get_vlans"

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        v = self.cli("show vlans")
        return cast(
            "list[GetVlansItem]",
            [{"vlan_id": int(row[0]), "name": row[1]} for row in parse_table(v)],
        )
