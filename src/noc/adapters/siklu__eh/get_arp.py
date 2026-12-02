# ---------------------------------------------------------------------
# Siklu.EH.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetarp import BaseGetARP, GetARPItem

from .profile import SikluEHProfile


class Script(BaseGetARP[SikluEHProfile]):
    name = "Siklu.EH.get_arp"

    def execute(self) -> list[GetARPItem]:
        v = self.cli("show arp")
        r = []
        for l in v.splitlines():
            parts = l.split()
            if len(parts) == 3 and parts[2] == "dynamic":
                r.append({"ip": parts[0], "mac": parts[1]})
        return r
