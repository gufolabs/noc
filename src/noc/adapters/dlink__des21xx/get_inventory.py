# ---------------------------------------------------------------------
# DLink.DES21xx.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import DLinkDES21xxProfile


class Script(BaseGetInventory[DLinkDES21xxProfile]):
    name = "DLink.DES21xx.get_inventory"
    cache = True
    rx_ver = re.compile(
        r"Product Name:(?P<platform>\S+).+Firmware Version:(?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        match = self.ensure_search(self.rx_ver, self.cli("show switch"))
        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "number": "1",
                    "vendor": "DLINK",
                    "part_no": [match.group("platform")],
                }
            ],
        )
