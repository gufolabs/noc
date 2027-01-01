# ---------------------------------------------------------------------
# Huawei.MA5300.get_arp
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import HuaweiMA5300Profile


class Script(BaseGetARP[HuaweiMA5300Profile]):
    name = "Huawei.MA5300.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\d+\S+)\s+(?P<mac>\S+)\s+(?P<vlan>\d+)\s+(?P<interface>\S+)\s+(?P<type>\S+)$"
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        s = self.cli("show arp all")
        r = []
        for l in s.split("\n"):
            match = self.rx_line.match(l.strip())
            if not match:
                continue
            r.append(
                {
                    "ip": match.group("ip"),
                    "mac": match.group("mac"),
                    "interface": match.group("interface"),
                }
            )
        return cast("list[GetARPItem]", r)
