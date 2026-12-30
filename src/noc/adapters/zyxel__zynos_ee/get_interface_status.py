# ---------------------------------------------------------------------
# Zyxel.ZyNOS_EE.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import ZyxelZyNOSEEProfile


class Script(BaseGetInterfaceStatus[ZyxelZyNOSEEProfile]):
    name = "Zyxel.ZyNOS_EE.get_interface_status"

    rx_link = re.compile(
        r"^( |)(?P<interface>\d+)\s+\d+\s+(?P<status>\d)\s+\S+\s+\S+\s+\S+$", re.MULTILINE
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []

        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                if interface is None:
                    # Join # IF-MIB::ifIndex, IF-MIB::ifOperStatus
                    for n, s in self.snmp.join_tables(
                        "1.3.6.1.2.1.2.2.1.1", "1.3.6.1.2.1.2.2.1.8", max_index=1023
                    ):
                        r.append({"interface": n, "status": int(s) == 1})  # ifOperStatus up(1)
                    return cast("list[GetInterfaceStatusItem]", r)
                n = self.snmp.get(f"1.3.6.1.2.1.2.2.1.1.{int(interface)}")
                s = self.snmp.get(f"1.3.6.1.2.1.2.2.1.8.{int(interface)}")
                return [{"interface": n, "status": int(s) == 1}]

        # Fallback to CLI
        try:
            s = self.cli("sys sw portstatus")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        for match in self.rx_link.finditer(s):
            if interface is None:
                r.append(
                    {"interface": match.group("interface"), "status": match.group("status") == "1"}
                )
            else:
                iface = match.group("interface")
                if interface == iface:
                    r = [{"interface": iface, "status": match.group("status") == "1"}]
        if not r:
            raise self.NotSupportedError
        return cast("list[GetInterfaceStatusItem]", r)
