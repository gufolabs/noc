# ---------------------------------------------------------------------
# Vitesse.VSC.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import VitesseVSCProfile


class Script(BaseGetInterfaceStatus[VitesseVSCProfile]):
    name = "Vitesse.VSC.get_interface_status"

    rx_port = re.compile(
        r"^(?P<port>(?:Gi|2.5Gi|10Gi)\S+ \S+)\s+\S+\s+\S+\s+\d+\s+\S+\s+(?P<oper_status>\S+)",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        for match in self.rx_port.finditer(self.cli("show interface * status")):
            if (interface is not None) and (interface == match.group("port")):
                return cast(
                    "list[GetInterfaceStatusItem]",
                    [
                        {
                            "interface": match.group("port"),
                            "status": match.group("oper_status") != "Down",
                        }
                    ],
                )
            r.append(
                {"interface": match.group("port"), "status": match.group("oper_status") != "Down"}
            )
        return cast("list[GetInterfaceStatusItem]", r)
