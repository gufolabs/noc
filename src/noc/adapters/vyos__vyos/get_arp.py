# ---------------------------------------------------------------------
# VyOS.VyOS.get_arp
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

from .profile import VyOSVyOSProfile


class Script(BaseGetARP[VyOSVyOSProfile]):
    name = "VyOS.VyOS.get_arp"
    always_prefer = "S"

    def execute_cli(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        cmd = "show arp"
        if interface is not None:
            cmd += f"interface {interface}"
        v = self.cli(cmd)
        r = []
        t = parse_table(v)
        r.extend({"ip": i[0], "mac": i[2], "interface": i[1]} for i in t if i[2] != "")
        return cast("list[GetARPItem]", r)
