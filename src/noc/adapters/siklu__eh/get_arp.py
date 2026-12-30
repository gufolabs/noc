# ---------------------------------------------------------------------
# Siklu.EH.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import SikluEHProfile


class Script(BaseGetARP[SikluEHProfile]):
    name = "Siklu.EH.get_arp"

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        v = self.cli("show arp")
        r = []
        for l in v.splitlines():
            parts = l.split()
            if len(parts) == 3 and parts[2] == "dynamic":
                r.append({"ip": parts[0], "mac": parts[1]})
        return cast("list[GetARPItem]", r)
