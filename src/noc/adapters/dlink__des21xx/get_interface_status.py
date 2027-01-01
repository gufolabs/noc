# ---------------------------------------------------------------------
# DLink.DES21xx.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import DLinkDES21xxProfile


class Script(BaseGetInterfaceStatus[DLinkDES21xxProfile]):
    name = "DLink.DES21xx.get_interface_status"
    cache = True
    rx_link = re.compile(
        r"^(?P<interface>\d+)\s+([01M HFaulf]+|Auto)\s+"
        r"\S+\s+\S+\s+(?P<status>([01M HFaulf]+|Down))$",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        """
        if self.has_snmp():
            try:
                r = []
                if interface is None:
                    # Join # IF-MIB::ifName, IF-MIB::ifOperStatus
                    for n, s in self.snmp.join_tables("1.3.6.1.2.1.31.1.1.1.1",
                                                      "1.3.6.1.2.1.2.2.1.8",
                                                      max_index=1023):
                        r += [{"interface": n, "status": int(s) == 1}]  # ifOperStatus up(1)
                    return r
                else:
                    n = self.snmp.get("1.3.6.1.2.1.31.1.1.1.1.%d" % int(interface))
                    s = self.snmp.get("1.3.6.1.2.1.2.2.1.8.%d" % int(interface))
                    return [{"interface": n, "status": int(s) == 1}]
            except TimeoutError:
                pass
        # Fallback to CLI
        """
        if interface is None:
            interface = ""
        try:
            s = self.cli(f"show ports {interface}", cached=True)
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e

        return cast(
            "list[GetInterfaceStatusItem]",
            [
                {
                    "interface": match.group("interface").lstrip("0"),
                    "status": match.group("status").lower() != "down",
                }
                for match in self.rx_link.finditer(s)
            ],
        )
