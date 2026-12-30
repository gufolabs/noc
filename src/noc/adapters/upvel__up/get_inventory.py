# ---------------------------------------------------------------------
# Upvel.UP.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory
from noc.core.text import parse_table

from .profile import UpvelUPProfile


class Script(BaseGetInventory[UpvelUPProfile]):
    name = "Upvel.UP.get_inventory"

    def execute_cli(self, **kwargs: Any) -> list[GetInventory]:
        v = self.scripts.get_version()
        r = [{"type": "CHASSIS", "vendor": "UPVEL", "part_no": v["platform"]}]
        try:
            v = self.cli("show ddm")
        except self.CLISyntaxError:
            return cast("list[GetInventory]", r)
        for i in parse_table(v, expand_columns=True):
            ifname = i[0]
            vendor = i[1]
            part_no = i[2]
            if not vendor or not part_no:
                continue
            if vendor == "OEM":
                part_no = "NoName | Transceiver | 1G | SFP"
            r.append(
                {
                    "type": "XCVR",
                    "vendor": vendor,
                    "part_no": part_no,
                    "number": ifname.split("/")[1],
                    "serial": i[4],
                    "description": (f"{i[3]} {i[5]}").strip(),
                }
            )
        return cast("list[GetInventory]", r)
