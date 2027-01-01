# ---------------------------------------------------------------------
# Eltex.MES24xx.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem
from noc.core.text import parse_table

from .profile import EltexMES24xxProfile


class Script(BaseGetARP[EltexMES24xxProfile]):
    name = "Eltex.MES24xx.get_arp"

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        for i in parse_table(self.cli("show ip arp"), expand_columns=True):
            if interface is not None and interface != i[3]:
                continue
            r.append({"ip": i[0], "mac": i[1], "interface": i[3]})
        return cast("list[GetARPItem]", r)
