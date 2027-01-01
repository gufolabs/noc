# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem
from noc.core.text import parse_table

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetARP[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_arp"

    def execute(self, interface=None, **kwargs: Any) -> list[GetARPItem]:
        cmd = "show arp"
        if interface is not None:
            cmd += f" interface {interface}"
        v = self.cli(cmd)
        r = []
        t = parse_table(v)
        for i in t:
            if i[0].startswith("Total Entries"):
                break
            r.append({"ip": i[0], "mac": i[1], "interface": i[2]})
        return cast("list[GetARPItem]", r)
