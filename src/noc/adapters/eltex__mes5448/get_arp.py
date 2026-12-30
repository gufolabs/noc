# ---------------------------------------------------------------------
# Eltex.MES5448.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem
from noc.core.text import parse_table

from .profile import EltexMES5448Profile


class Script(BaseGetARP[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_arp"

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for i in parse_table(self.cli("show arp")):
            if interface is not None and interface != i[2]:
                continue
            r.append({"ip": i[0], "mac": i[1], "interface": i[2]})
        return cast("list[GetARPItem]", r)
