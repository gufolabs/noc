# ---------------------------------------------------------------------
# Angtel.Topaz.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import AngtelTopazProfile


class Script(BaseGetInterfaceStatus[AngtelTopazProfile]):
    name = "Angtel.Topaz.get_interface_status"
    cache = True

    rx_port = re.compile(
        r"^(?P<port>(?:Fa|Gi|Te|Po)\S+)\s+\S+\s+\S+\s+\S+\s+\S+\s+\S+\s+"
        r"(?P<oper_status>Up|Down|Not Present)",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        v = self.cli("show interfaces status", cached=True)
        for match in self.rx_port.finditer(v):
            if (interface is not None) and (interface == match.group("port")):
                return cast(
                    "list[GetInterfaceStatusItem]",
                    [
                        {
                            "interface": match.group("port"),
                            "status": match.group("oper_status") == "Up",
                        }
                    ],
                )
            r.append(
                {"interface": match.group("port"), "status": match.group("oper_status") == "Up"}
            )
        return cast("list[GetInterfaceStatusItem]", r)
