# ---------------------------------------------------------------------
# Zhone.Bitstorm.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import ZhoneBitstormProfile


class Script(BaseGetARP[ZhoneBitstormProfile]):
    name = "Zhone.Bitstorm.get_arp"

    rx_line = re.compile(
        r"^\s*(?P<ip>\d+\.\d+\.\d+\.\d+)\s+(?P<mac>\S+)\s+\S+\s+(?P<interface>\S*)",
        re.MULTILINE,
    )

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        with suppress(self.CLISyntaxError):
            v = self.cli("show management arp")
            for match in self.rx_line.finditer(v):
                iface = match.group("interface")
                if interface and interface != iface:
                    continue
                r.append({"interface": iface, "ip": match.group("ip"), "mac": match.group("mac")})
        return cast("list[GetARPItem]", r)
