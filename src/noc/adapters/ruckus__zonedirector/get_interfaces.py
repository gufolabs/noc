# ---------------------------------------------------------------------
# Ruckus.ZoneDirector.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces

from .profile import RuckusZoneDirectorProfile


class Script(BaseGetInterfaces[RuckusZoneDirectorProfile]):
    name = "Ruckus.ZoneDirector.get_interfaces"

    rx_iface = re.compile(
        r"\s*Interface=\s+(?P<name>\S+)\n"
        r"\s*MAC\sAddress=\s+(?P<mac>\S+)\n"
        r"\s*Physical\sLink=\s+(?P<admin_status>up|down)\n",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaces]:
        interfaces = []
        # Ethernet ports
        v = self.cli("show ethinfo")
        interfaces.extend(
            {
                "name": match.group("name"),
                "type": "physical",
                "mac": match.group("mac"),
                "admin_status": match.group("admin_status").lower() == "up",
                "subinterfaces": [
                    {
                        "name": match.group("name"),
                        "mac": match.group("mac"),
                        "admin_status": match.group("admin_status").lower() == "up",
                        "enabled_afi": ["BRIDGE"],
                    }
                ],
            }
            for match in self.rx_iface.finditer(v)
        )
        return cast("list[GetInterfaces]", [{"interfaces": interfaces}])
