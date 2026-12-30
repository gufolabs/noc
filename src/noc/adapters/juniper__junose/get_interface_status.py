# ---------------------------------------------------------------------
# Juniper.JUNOSe.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import JuniperJUNOSeProfile


class Script(BaseGetInterfaceStatus[JuniperJUNOSeProfile]):
    name = "Juniper.JUNOSe.get_interface_status"

    rx_interface_status = re.compile(r"(?P<interface>\S+)\s+is\s+(?P<status>Up|Down)")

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
        v = self.profile.get_interfaces_list(self)
        if interface:
            cmd = f"show interface {interface} | include Administrative status"
            s = self.cli(cmd)
            match = self.rx_interface_status.search(s)
            if match:
                return cast(
                    "list[GetInterfaceStatusItem]",
                    [
                        {
                            "interface": match.group("interface"),
                            "status": match.group("status") == "Up",
                        }
                    ],
                )
        else:
            for interface in v:
                cmd = f"show interface {interface} | include Administrative status"
                s = self.cli(cmd)
                match = self.rx_interface_status.search(s)
                if match:
                    r.append(
                        {
                            "interface": match.group("interface"),
                            "status": match.group("status") == "Up",
                        }
                    )
        return cast("list[GetInterfaceStatusItem]", r)
