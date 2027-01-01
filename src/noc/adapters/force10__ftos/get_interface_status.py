# ---------------------------------------------------------------------
# Force10.FTOS.get_interface_status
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

from .profile import Force10FTOSProfile

rx_interface_status = re.compile(
    r"^(?P<interface>\S+\s+\S+)\s+is\s+\S+,\s+line\s+protocol\s+is\s+(?P<status>up|down).*$",
    re.IGNORECASE,
)


class Script(BaseGetInterfaceStatus[Force10FTOSProfile]):
    name = "Force10.FTOS.get_interface_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        if self.has_snmp():
            with suppress(TimeoutError):
                r = []
                # IF-MIB::ifName, IF-MIB::ifOperStatus
                for n, s in self.snmp.join_tables("1.3.6.1.2.1.31.1.1.1.1", "1.3.6.1.2.1.2.2.1.8"):
                    # ifOperStatus up(1)
                    r.append({"interface": n, "status": int(s) == 1})
                return cast("list[GetInterfaceStatusItem]", r)
        # Fallback to CLI
        r = []
        if interface:
            cmd = f'show interface {interface} | grep "line protocol is"'
        else:
            cmd = 'show interface | grep "line protocol is"'

        for l in self.cli(cmd).splitlines():
            match = rx_interface_status.match(l)
            if match:
                r.append(
                    {"interface": match.group("interface"), "status": match.group("status") == "up"}
                )
        return cast("list[GetInterfaceStatusItem]", r)
