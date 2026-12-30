# ----------------------------------------------------------------------
# Ttronics.KUB.get_interfaces
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces

from .profile import TtronicsKUBProfile


class Script(BaseGetInterfaces[TtronicsKUBProfile]):
    name = "Ttronics.KUB.get_interfaces"

    def execute_snmp(self, **kwargs: Any) -> list[GetInterfaces]:
        mac = self.snmp.get("1.3.6.1.4.1.51315.1.20.0")
        return cast(
            "list[GetInterfaces]",
            [
                {
                    "interfaces": [
                        {
                            "type": "physical",
                            "name": "eth0",
                            "admin_status": True,
                            "oper_status": True,
                            "mac": mac,
                            "snmp_ifindex": 100,
                            "hints": ["noc::interface::role::uplink"],
                            "subinterfaces": [],
                        }
                    ]
                }
            ],
        )
