# ---------------------------------------------------------------------
# Zyxel.DSLAM.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import ZyxelDSLAMProfile


class Script(BaseGetInventory[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_inventory"

    rx_hw = re.compile(
        r"^\s*Model\s*:\s+(?:\S+ / )?(?P<part_no>\S+)\s*\n"
        r"^.+?\n"
        r"^\s*Hardware version\s*:\s+(?P<revision>\S+)\s*\n"
        r"^\s*Serial number\s*:\s+(?P<serial>\S+)\s*\n",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        match = self.ensure_search(self.rx_hw, self.cli("sys info show"))
        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "vendor": "ZYXEL",
                    "part_no": match.group("part_no"),
                    "serial": match.group("serial"),
                    "revision": match.group("revision"),
                }
            ],
        )
