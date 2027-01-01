# ---------------------------------------------------------------------
# ElectronR.KO01M.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx, GetInterfaceStatusEx

from .profile import ElectronRKO01MProfile


class Script(BaseGetInterfaceStatusEx[ElectronRKO01MProfile]):
    name = "ElectronR.KO01M.get_interface_status_ex"
    requires = []

    def execute_snmp(self, interfaces=None, **kwargs: Any) -> list[GetInterfaceStatusEx]:
        return cast(
            "list[GetInterfaceStatusEx]",
            [
                {
                    "interface": "eth0",
                    "admin_status": True,
                    "oper_status": True,
                    "full_duplex": False,
                    "in_speed": 10000,
                    "out_speed": 10000,
                }
            ],
        )
