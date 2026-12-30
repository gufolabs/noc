# ---------------------------------------------------------------------
# Iskratel.MBAN.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import IskratelMBANProfile


class Script(BaseGetInterfaceStatus[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_interface_status"

    rx_port = re.compile(
        r"^(?P<port>\S+?\d+)(\:\d+\_\d+)?\s+(?P<admin_status>Yes|No)\s+"
        r"(?P<oper_status>Yes|No)\s+",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        cmd = "show interface"
        if interface is not None:
            cmd += f" interface {interface}"
        r.extend(
            {"interface": match.group("port"), "status": match.group("oper_status") != "No"}
            for match in self.rx_port.finditer(self.cli(cmd))
        )
        return cast("list[GetInterfaceStatusItem]", r)
