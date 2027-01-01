# ---------------------------------------------------------------------
# Linksys.SPS2xx.get_interface_status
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

from .profile import LinksysSPS2xxProfile


class Script(BaseGetInterfaceStatus[LinksysSPS2xxProfile]):
    name = "Linksys.SPS2xx.get_interface_status"

    rx_interface_status = re.compile(
        r"^(?P<interface>\S+)\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+(?P<status>Up|Down)\s+\S+\s+\S",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        # Try snmp first
        if self.has_snmp():
            with suppress(TimeoutError):
                for n, s in self.snmp.join_tables(
                    "1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"
                ):  # IF-MIB
                    if n[:1] == "e" or n[:1] == "g":
                        if interface:
                            if n == interface:
                                r.append({"interface": n, "status": int(s) == 1})
                        else:
                            r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)

        # Fallback to CLI
        if interface:
            cmd = f"show interfaces status ethernet {interface}"
        else:
            cmd = "show interfaces status"
        r.extend(
            {
                "interface": match.group("interface"),
                "status": match.group("status").lower() == "up",
            }
            for match in self.rx_interface_status.finditer(self.cli(cmd))
        )
        return cast("list[GetInterfaceStatusItem]", r)
