# ----------------------------------------------------------------------
# Raisecom.RCIOS.get_inventory
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory
from noc.core.text import parse_kv

from .profile import RaisecomRCIOSProfile


class Script(BaseGetInventory[RaisecomRCIOSProfile]):
    name = "Raisecom.RCIOS.get_inventory"
    cache = True

    kv_map = {
        "version": "version",
        "device": "platform",
        "serial number": "serial",
        "bootrom version": "bootprom",
        "ios version": "hw_version",
        "mainboard": "prod_version",
    }

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        v = self.cli("show version", cached=True)
        r = parse_kv(self.kv_map, v, sep=":")
        if "prod_version" in r:
            r["prod_version"] = r["prod_version"].split(":")[-1].strip(" .")
        return cast(
            "list[GetInventory]",
            [
                {
                    "type": "CHASSIS",
                    "number": "0",
                    "vendor": "Raisecom",
                    "part_no": r["platform"],
                    "revision": r["prod_version"],
                    "serial": r["serial"],
                    "description": "",
                }
            ],
        )
