# ---------------------------------------------------------------------
# Eltex.ESR.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem
from noc.core.text import parse_table

from .profile import EltexESRProfile


class Script(BaseGetARP[EltexESRProfile]):
    name = "Eltex.ESR.get_arp"

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        r = []
        c = self.cli("show arp")
        for iface, ip, mac, state, age in parse_table(c):
            if (interface is not None) and (interface != iface):
                continue
            if mac == "--":
                mac = None
            r.append({"ip": ip, "mac": mac, "interface": iface})
        return cast("list[GetARPItem]", r)
