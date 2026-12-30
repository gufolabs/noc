# ---------------------------------------------------------------------
# SKS.SKS.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import SKSSKSProfile


class Script(BaseGetInterfaceStatus[SKSSKSProfile]):
    name = "SKS.SKS.get_interface_status"

    rx_port1 = re.compile(
        r"^(?P<port>(?:Gi|Te|Po)\S+)\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+"
        r"(?P<oper_status>Up|Down|Not Present)",
        re.MULTILINE | re.IGNORECASE,
    )
    rx_port2 = re.compile(
        r"^(?P<port>[fgt]\d\S*).*?\n?.*?(?P<oper_status>up|down).*\n", re.MULTILINE
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        try:
            c = self.cli("show interfaces status", cached=True)
            rx_port = self.rx_port1
        except self.CLISyntaxError:
            c = self.cli("show interface brief")
            rx_port = self.rx_port2
        for match in rx_port.finditer(c):
            if (interface is not None) and (interface == match.group("port")):
                return cast(
                    "list[GetInterfaceStatusItem]",
                    [
                        {
                            "interface": match.group("port"),
                            "status": match.group("oper_status").lower() == "up",
                        }
                    ],
                )
            r.append(
                {
                    "interface": match.group("port"),
                    "status": match.group("oper_status").lower() == "up",
                }
            )
        return cast("list[GetInterfaceStatusItem]", r)
