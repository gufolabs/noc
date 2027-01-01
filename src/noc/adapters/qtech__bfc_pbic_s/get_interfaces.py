# ----------------------------------------------------------------------
# Qtech.BFC_PBIC_S.get_interfaces
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces

from .profile import QtechBFCPBICSProfile


class Script(BaseGetInterfaces[QtechBFCPBICSProfile]):
    name = "Qtech.BFC_PBIC_S.get_interfaces"
    cache = True

    def execute_snmp(self, **kwargs: Any) -> list[GetInterfaces]:
        mac = self.snmp.get("1.3.6.1.3.55.1.2.2.0")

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
