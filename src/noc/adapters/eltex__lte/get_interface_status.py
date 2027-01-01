# ---------------------------------------------------------------------
# Eltex.LTE.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import EltexLTEProfile


class Script(BaseGetInterfaceStatus[EltexLTEProfile]):
    name = "Eltex.LTE.get_interface_status"
    cache = True

    rx_port = re.compile(r"^(?P<interface>\d+)\s+(?P<status>up|down)\s+", re.MULTILINE)

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        with self.profile.switch(self):
            cmd = self.cli("show ports", cached=True)
            for match in self.rx_port.finditer(cmd):
                if interface is not None and interface == match.group("interface"):
                    return cast(
                        "list[GetInterfaceStatusItem]",
                        [
                            {
                                "interface": match.group("interface"),
                                "status": match.group("status") == "up",
                            }
                        ],
                    )
                r.append(
                    {
                        "interface": match.group("interface"),
                        "status": match.group("status") == "up",
                    }
                )
        return cast("list[GetInterfaceStatusItem]", r)
