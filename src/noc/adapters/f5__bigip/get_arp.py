# ---------------------------------------------------------------------
# f5.BIGIP.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import f5BIGIPProfile


class Script(BaseGetARP[f5BIGIPProfile]):
    name = "f5.BIGIP.get_arp"

    # 10.10.10.10  10.10.10.10  0:50:56:99:77:6    /Common/VM_Net          29             resolved
    rx_line = re.compile(
        r"^(?P<name>\S+)\s+"
        r"(?P<address>\S+)\s+"
        r"(?P<mac>\S+)\s+"
        r"(?P<vlan>\S+)\s+"
        r"(?P<expire>\d+)\s+"
        r"resolved$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("show /net arp all")
        for match in self.rx_line.finditer(v):
            mac = match.group("mac")
            if mac == "incomplete":
                continue
            r.append({"ip": match.group("address"), "mac": mac, "interface": match.group("vlan")})
        return cast("list[GetARPItem]", r)
