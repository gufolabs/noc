# ---------------------------------------------------------------------
# Ericsson.MINI_LINK.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import EricssonMINILINKProfile


class Script(BaseGetARP[EricssonMINILINKProfile]):
    name = "Ericsson.MINI_LINK.get_arp"

    rx_line = re.compile(
        r"^\s*(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+ether\s+"
        r"(?P<mac>\S+)\s+\S+\s+(?P<interface>\S+)\s*$",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for match in self.rx_line.finditer(self.cli_clean("show arp")):
            iface = match.group("interface")
            if (interface is not None) and (interface != iface):
                continue
            r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
