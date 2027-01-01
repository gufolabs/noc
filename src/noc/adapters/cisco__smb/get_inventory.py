# ----------------------------------------------------------------------
# Cisco.SMB.get_inventory
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import CiscoSMBProfile


class Script(BaseGetInventory[CiscoSMBProfile]):
    name = "Cisco.SMB.get_inventory"

    rx_item = re.compile(
        r"^NAME: \"(?P<name>[^\"]+)\",?\s+DESCR: \"(?P<descr>[^\"]+)\"\s*\n"
        r"PID:\s+(?P<pid>\S+)?\s*,?\s+VID:\s+(?P<vid>[\S ]+)?\s*,?\s+"
        r"SN: (?P<serial>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetInventory]:
        match = self.ensure_search(self.rx_item, self.cli("show inventory"))
        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "vendor": "CISCO",
                    "part_no": [match.group("pid")],
                    "revision": match.group("vid").strip(),
                    "serial": match.group("serial"),
                    "description": match.group("descr"),
                }
            ],
        )
