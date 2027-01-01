# ---------------------------------------------------------------------
# Aruba.ArubaOS.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces

from .profile import ArubaArubaOSProfile


class Script(BaseGetInterfaces[ArubaArubaOSProfile]):
    name = "Aruba.ArubaOS.get_interfaces"

    type_map = {
        "et": "physical",
        "ma": "management",
        "vl": "SVI",
        "po": "aggregated",
        "lo": "loopback",
    }

    rx_iface = re.compile(
        r"^(?P<name>\S+) is \S+, line protocol is \S+\n"
        r"Hardware is [^,]+, address is (?P<mac>\S+)",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetInterfaces]:
        interfaces = []
        # Ethernet ports
        v = self.cli("show interface")
        interfaces.extend(
            {
                "name": match.group("name"),
                "type": "physical",
                "mac": match.group("mac"),
                "subinterfaces": [],
            }
            for match in self.rx_iface.finditer(v)
        )
        return cast("list[GetInterfaces]", [{"interfaces": interfaces}])
