# ----------------------------------------------------------------------
# HP.Procurve.get_inventory
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory
from noc.core.text import parse_table

from .profile import HPProCurveProfile


class Script(BaseGetInventory[HPProCurveProfile]):
    name = "HP.ProCurve.get_inventory"

    rx_chassis = re.compile(
        r"^\s*Chassis:\s+\d\S+\s+(?P<part_no>\S+)\!?\s+Serial Number:\s+(?P<serial>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_mng = re.compile(
        r"^\s*Management Module:\s+(?P<part_no>\S+)\s+Serial Number:\s+(?P<serial>\S+)\s+",
        re.MULTILINE,
    )
    rx_linecard = re.compile(r"^HP (?P<part_no>\S+) \S+", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetInventory]:
        try:
            v = self.cli("sh mod")
        except self.CLISyntaxError:
            v = self.scripts.get_version()
            return cast(
                "list[GetInventory]",
                [{"type": "CHASSIS", "vendor": "HP", "part_no": v["platform"]}],
            )
        match = self.ensure_search(self.rx_chassis, v)
        r = [
            {
                "type": "CHASSIS",
                "vendor": "HP",
                "part_no": match.group("part_no"),
                "serial": match.group("serial"),
            }
        ]
        match = self.rx_mng.search(v)
        if match:
            r.append(
                {
                    "type": "MODULE",
                    "vendor": "HP",
                    "part_no": match.group("part_no"),
                    "serial": match.group("serial"),
                }
            )
        t = parse_table(v, allow_wrap=True)
        for i in t:
            match = self.ensure_search(self.rx_linecard, i[1])
            r.append(
                {
                    "type": "LINECARD",
                    "number": i[0],
                    "vendor": "HP",
                    "part_no": match.group("part_no"),
                    "serial": i[2],
                    "revision": i[5],
                    "description": i[1],
                }
            )
        v = self.cli("show system power-supply")
        t = parse_table(v, allow_wrap=True)
        r.extend(
            {
                "type": "PSU",
                "number": i[0],
                "vendor": "HP",
                "part_no": i[1],
                "description": f"{i[3]} / {i[4]} Watt",
            }
            for i in t
        )
        return cast("list[GetInventory]", r)
