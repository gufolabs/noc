# ---------------------------------------------------------------------
# Iskratel.MSAN.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import IskratelMSANProfile


class Script(BaseGetInterfaceStatus[IskratelMSANProfile]):
    name = "Iskratel.MSAN.get_interface_status"

    rx_port = re.compile(
        r"^(?P<port>\d+/\d+)\s+(?:\s+|PC|PC Mbr)\s+"
        r"(?P<admin_status>Enable|Disable)\s+"
        r"(?:Auto|1000 Full)\s+"
        r"(?:\s+|Auto|100 Full|1000 Full)\s+"
        r"(?P<oper_status>Up|Down)\s+(?:Enable|Disable)\s+"
        r"(?:Enable|Disable)(?P<descr>.*?)?\n",
        re.MULTILINE,
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        for match in self.rx_port.finditer(self.cli("show port all")):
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
