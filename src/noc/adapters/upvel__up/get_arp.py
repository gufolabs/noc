# ---------------------------------------------------------------------
# Upvel.UP.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Pyton modules
# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import UpvelUPProfile


class Script(BaseGetARP[UpvelUPProfile]):
    name = "Upvel.UP.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>\d+\.\d+\.\d+\.\d+)\s+via\s+(?P<interface>\S+):(?P<mac>\S+)\s*$",
        re.MULTILINE,
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("show ip arp")
        for match in self.rx_line.finditer(v):
            if (interface is not None) and interface != match.group("interface"):
                continue
            r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
