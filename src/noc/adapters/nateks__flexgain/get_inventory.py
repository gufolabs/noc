# ---------------------------------------------------------------------
# Nateks.FlexGain.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import NateksFlexGainProfile


class Script(BaseGetInventory[NateksFlexGainProfile]):
    name = "Nateks.FlexGain.get_inventory"

    rx_chassis = re.compile(
        r"^\s+Card Model\s*:.*\n"
        r"^\s+System Description\s*:(?P<description>.+)\n"
        r"^\s+Hardware Version\s*:.*\n"
        r"^\s+Firmware Version\s*:.*\n"
        r"^\s+Software Version\s*:.*\n"
        r"^\s+Model Information\s*:(?P<part_no1>.+)\n"
        r"^\s+Part Number\s*:(?P<part_no>.+)\n"
        r"^\s+HW Revision\s*:(?P<revision>.+)\n"
        r"^\s+S/N\s*:(?P<serial>.+)\n"
        r"^\s+Manufacture\s*:.*\n",  # Need more examples
        re.MULTILINE,
    )
    rx_slot = re.compile(
        r"^\s+Slot\s+(?P<number>\d+)\s*\n"
        r"^\s+Card Type\s*:(?P<description>.+)\n"
        r"^\s+CPLD Version\s*:.*\n"
        r"^\s+Hardware Version\s*:.*\n"
        r"^\s+Firmware Version\s*:.*\n"
        r"^\s+Model Information\s*:(?P<part_no1>.+)\n"
        r"^\s+Part Number\s*:(?P<part_no>.+)\n"
        r"^\s+HW Revision\s*:(?P<revision>.+)\n"
        r"^\s+Manufacture\s*:.*\n"  # Need more examples
        r"^\s+S/N\s*:(?P<serial>.+)\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        r = []
        v = self.cli("show system inventory")
        match = self.ensure_search(self.rx_chassis, v)
        r.append(
            {
                "type": "CHASSIS",
                "vendor": "Nateks",
                "part_no": [match.group("part_no").strip(), match.group("part_no1").strip()],
                "revision": match.group("revision").strip(),
                "serial": match.group("serial").strip(),
                "description": match.group("description").strip(),
            }
        )
        r.extend(
            {
                "number": match.group("number"),
                "type": "LINECARD",
                "vendor": "Nateks",
                "part_no": [match.group("part_no").strip(), match.group("part_no1").strip()],
                "revision": match.group("revision").strip(),
                "serial": match.group("serial").strip(),
                "description": match.group("description").strip(),
            }
            for match in self.rx_slot.finditer(v)
        )

        return cast("list[GetInventory]", r)
