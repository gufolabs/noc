# ---------------------------------------------------------------------
# Alstec.MSPU.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import AlstecMSPUProfile


class Script(BaseGetARP[AlstecMSPUProfile]):
    name = "Alstec.MSPU.get_arp"
    cache = True

    rx_line = re.compile(
        r"^\? \((?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\) at "
        r"(?P<mac>\S+) \[ether\] on (?P<interface>\S+)",
        re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        v = self.cli("context ip router arp show", cached=True)
        for match in self.rx_line.finditer(v):
            if (interface is not None) and (interface != match.group("interface")):
                continue
            r.append(match.groupdict())
        return cast("list[GetARPItem]", r)
