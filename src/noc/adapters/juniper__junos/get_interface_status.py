# ---------------------------------------------------------------------
# Juniper.JUNOS.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import JuniperJUNOSProfile


class Script(BaseGetInterfaceStatus[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_interface_status"

    rx_interface_status = re.compile(
        r"^Physical interface: (?P<interface>\S+)\s*,\s+.+Physical link is\s+(?P<oper>Up|Down)"
    )

    def execute_snmp(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        # Get interface status
        r = []
        # IF-MIB::ifName, IF-MIB::ifOperStatus
        for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
            if interface and interface == self.profile.convert_interface_name(n):
                return [{"interface": n, "status": int(s) == 1}]
            if not self.profile.valid_interface_name(self, n):
                continue
            r.append({"interface": n, "status": int(s) == 1})
        # XXX: Sometime snmpwalk return only loX interfaces
        if len(r) > 10:
            return cast("list[GetInterfaceStatusItem]", r)
        return []

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        cmd = "show interfaces media | match interface:"
        for l in self.cli(cmd).splitlines():
            match = self.rx_interface_status.search(l)
            if match:
                iface = match.group("interface")
                if not self.profile.valid_interface_name(self, iface):
                    continue
                if not interface or iface == interface:
                    r.append({"interface": iface, "status": match.group("oper") == "Up"})
        return cast("list[GetInterfaceStatusItem]", r)
