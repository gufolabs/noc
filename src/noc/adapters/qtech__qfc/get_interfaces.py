# ----------------------------------------------------------------------
# Qtech.QFC.get_interfaces
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces

from .profile import QtechQFCProfile


class Script(BaseGetInterfaces[QtechQFCProfile]):
    name = "Qtech.QFC.get_interfaces"

    def execute_snmp(self, **kwargs: Any) -> list[GetInterfaces]:
        if self.is_lite:
            mac = self.snmp.get("1.3.6.1.4.1.27514.103.0.4.0")
        else:
            mac = self.snmp.get("1.3.6.1.4.1.27514.102.0.4.0")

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
                            "hints": ["noc::interface::role::uplink"],
                            "snmp_ifindex": 100,
                            "subinterfaces": [],
                        }
                    ]
                }
            ],
        )
