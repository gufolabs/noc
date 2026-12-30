# ---------------------------------------------------------------------
# Qtech.QSW8200.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import QtechQSW8200Profile


class Script(BaseGetARP[QtechQSW8200Profile]):
    name = "Qtech.QSW8200.get_arp"

    rx_line = re.compile(r"^(?P<ip>[0-9\.]+)\s+(?P<mac>[0-9A-F\.]+)\s+(?P<iface>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        r = []
        cmd = self.cli("show arp")
        r.extend(
            {
                "ip": match.group("ip"),
                "mac": match.group("mac"),
                "interface": match.group("iface"),
            }
            for match in self.rx_line.finditer(cmd)
        )
        return cast("list[GetARPItem]", r)
