# ---------------------------------------------------------------------
# Huawei.MA5600T.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import HuaweiMA5600TProfile


class Script(BaseGetARP[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_arp"

    rx_arp1 = re.compile(
        r"^(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+(?P<mac>\S+)\s+"
        r"(?P<vlan>\d+)\s+(?P<interface>\d+\s*/\d+\s*/\d+\s*).*\n",
        re.MULTILINE,
    )
    rx_arp2 = re.compile(r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s*\n", re.MULTILINE)

    def execute_cli(self, **kwargs) -> list[GetARPItem]:
        r = []
        v = self.cli("display arp all")
        r.extend(
            {
                "ip": match.group("ip"),
                "mac": match.group("mac"),
                "interface": match.group("interface").replace(" ", ""),
            }
            for match in self.rx_arp1.finditer(v)
        )
        if not r:
            r.extend(match.groupdict() for match in self.rx_arp2.finditer(v))
        return cast("list[GetARPItem]", r)
