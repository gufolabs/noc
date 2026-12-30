# ---------------------------------------------------------------------
# Eltex.ESR.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import EltexESRProfile


class Script(BaseGetInventory[EltexESRProfile]):
    name = "Eltex.ESR.get_inventory"
    cache = True

    def execute_snmp(self, **kwargs) -> list[GetInventory]:
        entity = self.scripts.get_version()
        res = []
        res.append(
            {
                "type": "CHASSIS",
                "vendor": "Eltex",
                "part_no": entity["platform"],
                "serial": entity["caps"]["Chassis | Serial Number"],
                "revision": entity["caps"]["Chassis | HW Version"],
            }
        )
        for r in res:
            if r["type"] == "CHASSIS" and self.has_snmp():
                r.update({"sensors": self.get_chassis_sensors()})
        return cast("list[GetInventory]", res)

    def execute_cli(self, **kwargs) -> list[GetInventory]:
        entity = self.scripts.get_version()
        res = []
        res.append(
            {
                "type": "CHASSIS",
                "vendor": "Eltex",
                "part_no": entity["platform"],
                "serial": entity["caps"]["Chassis | Serial Number"],
                "revision": entity["caps"]["Chassis | HW Version"],
            }
        )
        for r in res:
            if r["type"] == "CHASSIS" and self.has_snmp():
                r.update({"sensors": self.get_chassis_sensors()})
        return cast("list[GetInventory]", res)

    def get_chassis_sensors(self):
        r = []
        # Fan state
        for i in [1, 2, 3, 4, 5]:
            for oid, v in self.snmp.getnext(f"1.3.6.1.4.1.89.53.15.1.{i + 3}"):
                if v != 1:
                    v = 0
                r.append(
                    {
                        "name": f"Fan-{i}",
                        "status": bool(v),
                        "description": f"State of Fan-{i}",
                        "measurement": "StatusEnum",
                        "labels": [
                            "noc::sensor::placement::internal",
                            "noc::sensor::mode::flag",
                            "noc::sensor::targer::fan",
                        ],
                        "snmp_oid": f"1.3.6.1.4.1.89.53.15.1.{i + 3}",
                    }
                )
        # Power Supply state
        for i in [1, 2]:
            for oid, v in self.snmp.getnext(f"1.3.6.1.4.1.89.53.15.1.{i + 1}"):
                if v != 1:
                    v = 0
                r.append(
                    {
                        "name": f"PS-{i}",
                        "status": bool(v),
                        "description": f"State of PS-{i}",
                        "measurement": "StatusEnum",
                        "labels": [
                            "noc::sensor::placement::internal",
                            "noc::sensor::mode::flag",
                            "noc::sensor::target::supply",
                        ],
                        "snmp_oid": f"1.3.6.1.4.1.89.53.15.1.{i + 1}",
                    }
                )
        return r
