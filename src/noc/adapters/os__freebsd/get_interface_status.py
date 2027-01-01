# ---------------------------------------------------------------------
# OS.FreeBSD.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_status import BaseGetInterfaceStatus, GetInterfaceStatusItem

from .profile import OSFreeBSDProfile


class Script(BaseGetInterfaceStatus[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_interface_status"
    rx_if_name = re.compile(r"^(?P<ifname>\S+): flags=[0-9a-f]+<\S+> metric \d+ mtu \d+$")

    rx_if_status = re.compile(
        r"^\tstatus: (?P<status>active|no carrier|inserted|no ring|associated|running)$"
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaceStatusItem]:
        r = []
        for s in self.cli("ifconfig -v", cached=True).splitlines():
            match = self.rx_if_name.search(s)
            if match:
                if_name = match.group("ifname")
                continue
            match = self.rx_if_status.search(s)
            if match:
                iface = {
                    "interface": if_name,
                    "status": not match.group("status").startswith("no "),
                }
                if (interface is not None) and (interface == if_name):
                    return cast("list[GetInterfaceStatusItem]", [iface])
                r.append(iface)
                continue
        return cast("list[GetInterfaceStatusItem]", r)
