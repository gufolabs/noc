# ---------------------------------------------------------------------
# Brocade.CER-ADV.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import BrocadeCERADVProfile

rx_interface_status = re.compile("^(?P<interface>\\S+)\\s+(?P<status>\\S+).+$", re.IGNORECASE)


class Script(BaseGetInterfaceStatus[BrocadeCERADVProfile]):
    name = "Brocade.CER-ADV.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                for i, n, s in self.snmp.join(["1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"]):
                    r.append({"interface": n, "status": int(s) == 1})

                return cast("list[GetInterfaceStatusItem]", r)

        r = []
        if interface:
            cmd = f"show interface brief | include ^{interface}"
        else:
            cmd = "show interface brief | excl Port"
        for ln in self.cli(cmd).splitlines():
            ln = ln.replace("Disabled", " Disabled ")
            ln = ln.replace("Up", " Up ")
            ln = ln.replace("DisabN", " Disabled N")
            match = rx_interface_status.match(ln)
            if match:
                r.append(
                    {
                        "interface": match.group("interface"),
                        "status": match.group("status").lower() == "up",
                    }
                )
        return cast("list[GetInterfaceStatusItem]", r)
