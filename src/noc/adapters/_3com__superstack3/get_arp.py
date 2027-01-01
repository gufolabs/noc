# ----------------------------------------------------------------------
# 3Com.SuperStack3.get_arp
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import _3ComSuperStack3Profile


class Script(BaseGetARP[_3ComSuperStack3Profile]):
    name = "3Com.SuperStack3.get_arp"

    rx_line = re.compile(
        r"^(?P<interface>\S+)\s+(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+"
        r"(?P<mac>\S+)\s+\S+\s*$",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        cmd = "protocol ip arp"
        if interface is not None:
            cmd += f" find {interface}"
        else:
            cmd += " detail all"
        for match in self.rx_line.finditer(self.cli(cmd)):
            mac = match.group("mac")
            interface = match.group("interface")
            if mac.lower() == "ff-ff-ff-ff-ff-ff":
                continue
            if not interface.startswith("1:"):
                interface = "1:" + interface
            r.append({"interface": interface, "ip": match.group("ip"), "mac": mac})
        return cast("list[GetARPItem]", r)
