# ---------------------------------------------------------------------
# Orion.NOS.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import OrionNOSProfile


class Script(BaseGetInterfaceStatus[OrionNOSProfile]):
    name = "Orion.NOS.get_interface_status"

    rx_port = re.compile(r"^\s*P?(?P<port>\d+)\s+\S+\s+(?P<oper_status>\S+)", re.MULTILINE)

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        if self.is_beta:
            port_count = self.profile.get_port_count(self)
            c = self.cli(f"show interface port-list 1-{int(port_count)}", cached=True)
            for match in self.rx_port.finditer(c):
                if (interface is not None) and (interface == match.group("port")):
                    return cast(
                        "list[GetInterfaceStatusItem]",
                        [
                            {
                                "interface": match.group("port"),
                                "status": "down" not in match.group("oper_status"),
                            }
                        ],
                    )
                r.append(
                    {
                        "interface": match.group("port"),
                        "status": "down" not in match.group("oper_status"),
                    }
                )
            return cast("list[GetInterfaceStatusItem]", r)

        for match in self.rx_port.finditer(self.cli("show interface port")):
            if (interface is not None) and (interface == match.group("port")):
                return cast(
                    "list[GetInterfaceStatusItem]",
                    [
                        {
                            "interface": match.group("port"),
                            "status": match.group("oper_status") != "down",
                        }
                    ],
                )
            r.append(
                {"interface": match.group("port"), "status": match.group("oper_status") != "down"}
            )
        return cast("list[GetInterfaceStatusItem]", r)
