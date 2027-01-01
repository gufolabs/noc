# ---------------------------------------------------------------------
# Alstec.7200.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import Alstec7200Profile


class Script(BaseGetInterfaceStatus[Alstec7200Profile]):
    name = "Alstec.7200.get_interface_status"

    rx_port = re.compile(r"^(?P<port>\d+/\d+).+(?P<oper_status>Up|Down)\s+", re.MULTILINE)

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        cmd = "show port"
        if interface is not None:
            cmd += f" {interface}"
        else:
            cmd += " all"
        r.extend(
            {"interface": match.group("port"), "status": match.group("oper_status") != "Down"}
            for match in self.rx_port.finditer(self.cli(cmd))
        )
        return cast("list[GetInterfaceStatusItem]", r)
