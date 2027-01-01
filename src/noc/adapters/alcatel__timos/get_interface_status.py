# ----------------------------------------------------------------------
# Alcatel.TIMOS.get_interface_status
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import AlcatelTIMOSProfile


class Script(BaseGetInterfaceStatus[AlcatelTIMOSProfile]):
    name = "Alcatel.TIMOS.get_interface_status"

    rx_port = re.compile(
        r"^(?P<interface>\d+/\d+/\d+|[AB]/\d+)\s+(?P<adm_status>Up|Down)\s+"
        r"(?P<oper_status>Yes|No)",
        re.MULTILINE,
    )
    rx_lag = re.compile(
        r"^(?P<number>\d+)\s+(?:up|down)\s+(?P<oper_status>up|down)\s+", re.MULTILINE
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        cmd = "show port"
        if interface:
            cmd += f" {interface}"
        r.extend(
            {
                "interface": match.group("interface"),
                "status": match.group("oper_status") == "Yes",
            }
            for match in self.rx_port.finditer(self.cli(cmd))
        )
        r.extend(
            {
                "interface": "lag-" + match.group("number"),
                "status": match.group("oper_status") == "up",
            }
            for match in self.rx_lag.finditer(self.cli("show lag"))
        )
        return cast("list[GetInterfaceStatusItem]", r)
