# ---------------------------------------------------------------------
# Supertel.K2X.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import SupertelK2XProfile


class Script(BaseGetInventory[SupertelK2XProfile]):
    name = "Supertel.K2X.get_inventory"
    cache = True

    rx_description = re.compile(r"^System Description:\s+(?P<description>.+)$", re.MULTILINE)
    rx_hardware = re.compile(r"^HW version\s+(?P<hardware>\S+)$", re.MULTILINE)
    rx_serial = re.compile(r"^Serial number\s*:\s*(?P<serial>\S+)$", re.MULTILINE)
    rx_platform = re.compile(r"^System Object ID:\s+(?P<platform>\S+)$", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                platform = self.snmp.get("1.3.6.1.2.1.1.2.0", cached=True)
                platform = self.profile.platforms[platform.split(".")[8]]
                description = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
                hardware = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.8.67108992", cached=True)
                serial = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.11.67108992", cached=True)
                return [
                    {
                        "type": "CHASSIS",
                        "number": "1",
                        "builtin": False,
                        "vendor": "Supertel",
                        "part_no": [platform],
                        "description": description,
                        "revision": hardware,
                        "serial": serial,
                    }
                ]

        # Fallback to CLI
        plat = self.cli("show system", cached=True)
        match = self.ensure_search(self.rx_platform, plat)
        platform = match.group("platform")
        platform = self.profile.platforms[platform.split(".")[8]]
        description = self.ensure_search(self.rx_description, plat)

        ver = self.cli("show version", cached=True)
        hardware = self.ensure_search(self.rx_hardware, ver)

        serial = self.cli("show system id", cached=True)
        serial = self.ensure_search(self.rx_serial, serial)

        return [
            {
                "type": "CHASSIS",
                "number": "1",
                "builtin": False,
                "vendor": "Supertel",
                "part_no": [platform],
                "description": description.group("description"),
                "revision": hardware.group("hardware"),
                "serial": serial.group("serial"),
            }
        ]
