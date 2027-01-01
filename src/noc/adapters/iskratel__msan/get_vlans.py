# ---------------------------------------------------------------------
# Iskratel.MSAN.get_vlans
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_vlans import BaseGetVlans, GetVlansItem

from .profile import IskratelMSANProfile


class Script(BaseGetVlans[IskratelMSANProfile]):
    name = "Iskratel.MSAN.get_vlans"
    cache = True

    rx_vlan = re.compile(r"^(?P<id>\d+)\s+(?P<name>\S+)?\s+\S+\s*", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        r = []
        try:
            c = self.cli("show vlan brief", cached=True)
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        for match in self.rx_vlan.finditer(c):
            if match.group("id") == "1":
                continue
            d = {"vlan_id": int(match.group("id"))}
            if match.group("name"):
                d["name"] = match.group("name")
            r.append(d)
        return cast("list[GetVlansItem]", r)
