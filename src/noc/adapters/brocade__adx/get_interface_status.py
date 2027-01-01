# ---------------------------------------------------------------------
# Brocade.ADX.get_interface_status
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

from .profile import BrocadeADXProfile


class Script(BaseGetInterfaceStatus[BrocadeADXProfile]):
    name = "Brocade.ADX.get_interface_status"

    rx_interface_status = re.compile(r"^(?P<interface>\S+)\s+(?P<status>\S+).+$")

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        if self.snmp and self.access_profile.snmp_ro:
            with suppress(TimeoutError):
                r = []
                for n, s in self.snmp.join_tables("1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"):
                    r.append({"interface": n, "status": int(s) == 1})

                return cast("list[GetInterfaceStatusItem]", r)

        r = []
        if interface:
            cmd = f"show interface brief | include ^{interface}"
        else:
            cmd = "show interface brief | excl Port"
        for line in self.cli(cmd).splitlines():
            # I do not, what do these lines :(
            # Need more examples
            line = line.replace("Disabled", " Disabled ")
            line = line.replace("Up", " Up ")
            line = line.replace("DisabN", " Disabled N")
            match = self.rx_interface_status.match(line)
            if match:
                r.append(
                    {
                        "interface": match.group("interface"),
                        "status": match.group("status").lower() == "up",
                    }
                )
        return cast("list[GetInterfaceStatusItem]", r)
