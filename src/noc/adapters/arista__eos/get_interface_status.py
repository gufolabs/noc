# ---------------------------------------------------------------------
# Arista.EOS.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import AristaEOSProfile


class Script(BaseGetInterfaceStatus[AristaEOSProfile]):
    name = "Arista.EOS.get_interface_status"

    rx_interface_status = re.compile(
        r"^(?P<interface>\S\S[\/\d]+).+?(?P<status>connected|notconnect)"
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        v = self.cli("show interfaces status")
        for line in v.splitlines():
            match = self.rx_interface_status.match(line)
            if match:
                r.append(
                    {
                        "interface": match.group("interface"),
                        "status": match.group("status") == "connected",
                    }
                )
        return cast("list[GetInterfaceStatusItem]", r)
