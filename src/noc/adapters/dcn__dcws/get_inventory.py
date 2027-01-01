# ---------------------------------------------------------------------
# DCN.DCWS.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import DCNDCWSProfile


class Script(BaseGetInventory[DCNDCWSProfile]):
    name = "DCN.DCWS.get_inventory"

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        v = self.scripts.get_version()
        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "vendor": "DCN",
                    "part_no": [v["platform"]],
                    "serial": v["attributes"]["Serial Number"],
                }
            ],
        )
