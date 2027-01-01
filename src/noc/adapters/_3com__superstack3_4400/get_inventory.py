# ----------------------------------------------------------------------
# 3Com.SuperStack3_4400.get_inventory
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import _3ComSuperStack34400Profile


class Script(BaseGetInventory[_3ComSuperStack34400Profile]):
    name = "3Com.SuperStack3_4400.get_inventory"

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        v = self.profile.get_hardware(self)
        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "vendor": "3COM",
                    "part_no": v["part_no"],
                    "revision": v["hardware"],
                    "serial": v["serial"],
                }
            ],
        )
