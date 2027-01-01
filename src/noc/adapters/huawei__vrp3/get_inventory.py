# ---------------------------------------------------------------------
# Huawei.VRP3.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import HuaweiVRP3Profile


class Script(BaseGetInventory[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_inventory"

    rx_slot = re.compile(
        r"^\s*FrameId:0 slotId:\s*(?P<number>\d+)\s*\n"
        r"^\s*\S+ Board:\s*\n"
        r"^\s*Pcb\s+Version:\s*(?P<part_no>\S+)\s+VER.(?P<revision>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs) -> list[GetInventory]:
        r = []
        v = self.scripts.get_version()
        platform = v["platform"]
        r.append({"type": "CHASSIS", "vendor": "HUAWEI", "part_no": platform})
        if self.is_ma5103:
            v = self.cli("show version 0/7")
        else:
            v = self.cli("show version 0")
        r.extend(
            {
                "type": "LINECARD",
                "number": match.group("number"),
                "vendor": "HUAWEI",
                "part_no": match.group("part_no"),
                "revision": match.group("revision"),
            }
            for match in self.rx_slot.finditer(v)
        )
        return cast("list[GetInventory]", r)
