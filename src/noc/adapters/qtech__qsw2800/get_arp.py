# ---------------------------------------------------------------------
# Qtech.QSW2800.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import QtechQSW2800Profile


class Script(BaseGetARP[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\S+)\s+(?P<mac>[0-9a-f\-]+)\s+\S+\s+(?P<iface>\S+)\s+\S+\s+\d+", re.MULTILINE
    )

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
