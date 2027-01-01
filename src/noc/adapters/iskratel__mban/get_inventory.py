# ---------------------------------------------------------------------
# Iskratel.MBAN.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import IskratelMBANProfile


class Script(BaseGetInventory[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_inventory"
    cache = True

    rx_inv1 = re.compile(
        r"^\s*(?P<number>\d+)\s+\S+\s+\S+\s+(?P<part_no>U\S+)\s+(?P<serial>[NZ]\S+)\s+",
        re.MULTILINE,
    )
    rx_inv2 = re.compile(
        r"^\s*(?P<number>\d+)\s+\S+\s+(?P<part_no>U\S+)\s+[UN]\S+\s+(?P<serial>[0-9A-Z\/]+)\s+",
        re.MULTILINE,
    )
    rx_cpu = re.compile(
        r"^\s*(?P<number>\d+)\s+\d+\s+CPU\S+\s+(?P<part_no>E\S+)\s+E\S+\s+"
        r"(?P<serial>[0-9A-Z]+)\s+",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        r = []
        c = self.cli("show board", cached=True)
        match = self.rx_inv1.search(c)
        if not match:
            match = self.ensure_search(self.rx_inv2, c)
        lc = {
            "type": "LINECARD",
            "number": match.group("number"),
            "vendor": "ISKRATEL",
            "part_no": match.group("part_no"),
        }
        if match.group("serial") != "N/A":
            lc["serial"] = match.group("serial")
        r.append(lc)
        match = self.rx_cpu.search(c)
        if match:
            r.append(
                {
                    "type": "CPU",
                    "number": match.group("number"),
                    "vendor": "ISKRATEL",
                    "part_no": match.group("part_no"),
                }
            )
        return cast("list[GetInventory]", r)
