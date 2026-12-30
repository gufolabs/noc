# ----------------------------------------------------------------------
# Alcatel.7324RU.get_inventory
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import Alcatel7324RUProfile


class Script(BaseGetInventory[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_inventory"

    rx_info = re.compile(
        r"Model:\s+7324\sRU\s(?P<hw1>\S+)\n.+Hardware\s"
        r"version:\s+(?P<hw2>\w+)\n\s+Serial\snumber:\s(?P<serial>\w+)",
        re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        s = self.cli("sys info show", cached=True)
        match = self.ensure_search(self.rx_info, s)
        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "vendor": "ALU",
                    "part_no": ["7324RU"],
                    "number": None,
                    "serial": match.group("serial"),
                    "revision": match.group("hw1") + " " + match.group("hw2"),
                }
            ],
        )
