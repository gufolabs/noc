# ---------------------------------------------------------------------
# Iskratel.MSAN.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import IskratelMSANProfile


class Script(BaseGetInventory[IskratelMSANProfile]):
    name = "Iskratel.MSAN.get_inventory"

    # Stuck response on command and broken next script on discovery
    keep_cli_session = False

    def execute_cli(self, **kwargs) -> list[GetInventory]:
        v = self.profile.get_hardware(self)
        r = {"vendor": "ISKRATEL", "part_no": v["part_no"], "serial": v["serial"]}
        if v["number"]:
            r["type"] = "LINECARD"
            r["number"] = v["number"]
        else:
            r["type"] = "CHASSIS"
        if "descr" in v:
            r["description"] = v["descr"]
        if "revision" in v:
            r["revision"] = v["hw_ver"]

        # TODO: use `show slot` command

        return cast("list[GetInventory]", [r])
