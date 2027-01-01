# ---------------------------------------------------------------------
# Rotek.BT.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx, GetInterfaceStatusEx
from noc.core.mib import mib

from .profile import RotekBTProfile


class Script(BaseGetInterfaceStatusEx[RotekBTProfile]):
    name = "Rotek.BT.get_interface_status_ex"
    requires = []

    def execute_snmp(self, interfaces=None, **kwargs: Any) -> list[GetInterfaceStatusEx]:
        result = []
        try:
            ifindex = self.snmp.get("1.3.6.1.2.1.2.2.1.1.1")
            name = self.snmp.get(mib["IF-MIB::ifDescr", ifindex])
            a_status = self.snmp.get(mib["IF-MIB::ifAdminStatus", ifindex])
            o_status = self.snmp.get(mib["IF-MIB::ifOperStatus", ifindex])
            result.append({"interface": name, "admin_status": a_status, "oper_status": o_status})
        except Exception:
            result.append({"interface": "st", "admin_status": True, "oper_status": True})

        return cast("list[GetInterfaceStatusEx]", result)
