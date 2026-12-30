# ---------------------------------------------------------------------
# DLink.DGS3100.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import DLinkDGS3100Profile


class Script(BaseGetInventory[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_inventory"

    rx_dev = re.compile(
        r"Device Type\s+:\s+(?P<part_no>\S+).+Boot PROM Version\s+:\s+"
        r"(?:Build\s+)?(?P<bootprom>\S+).+Hardware Version\s+:\s+"
        r"(?P<revision>\S+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_ser = re.compile(
        r"Serial Number\s+:\s+(?P<serial>.+)\nSystem Name", re.MULTILINE | re.DOTALL
    )
    rx_des = re.compile(r"Device Type\s+:\s+(?P<descr>.+?)\n")

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        s = self.cli("show switch", cached=True)
        match = self.ensure_search(self.rx_dev, s)
        part_no = match.group("part_no")
        revision = match.group("revision")
        serial = self.ensure_search(self.rx_ser, s).group("serial")
        description = self.ensure_search(self.rx_des, s).group("descr")

        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "number": "1",
                    "vendor": "DLINK",
                    "part_no": [part_no],
                    "revision": revision,
                    "serial": serial,
                    "description": description,
                }
            ],
        )
