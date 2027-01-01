# ---------------------------------------------------------------------
# AlliedTelesis.AT9400.get_interface_status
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

from .profile import AlliedTelesisAT9400Profile


class Script(BaseGetInterfaceStatus[AlliedTelesisAT9400Profile]):
    name = "AlliedTelesis.AT9400.get_interface_status"
    rx_line = re.compile(r"ifIndex\.+ ", re.IGNORECASE | re.MULTILINE)
    rx_if = re.compile(r"(?P<interface>\d+)", re.IGNORECASE | re.MULTILINE)
    rx_oper = re.compile(r"ifOperStatus\.+ (?P<status>Up|Down)", re.IGNORECASE | re.MULTILINE)

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        # Not tested. Must be identical in different vendors
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                # IF-MIB::ifName, IF-MIB::ifOperStatus
                for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
                    if not n.startswith("802.1Q Encapsulation Tag") and (
                        interface is not None and interface == n
                    ):
                        # ifOperStatus up(1)
                        r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)
        # Fallback to CLI
        if interface is None:
            interface = "ALL"
        try:
            v = self.cli(f"show interface {interface}")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e

        r = []
        for s in self.rx_line.split(v)[1:]:
            match = self.rx_if.search(s)
            if not match:
                continue
            iface = match.group("interface")
            match = self.rx_oper.search(s)
            if not match:
                continue
            status = match.group("status")
            r.append({"interface": iface, "status": status.lower() == "up"})
        return cast("list[GetInterfaceStatusItem]", r)
