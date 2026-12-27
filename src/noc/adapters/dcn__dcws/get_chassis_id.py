# ---------------------------------------------------------------------
# DCN.DCWS.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import DCNDCWSProfile


class Script(BaseGetChassisID[DCNDCWSProfile]):
    name = "DCN.DCWS.get_chassis_id"
    cache = True

    rx_first = re.compile(r"^\s*CPU\s+MAC\s+(?P<fmac>\S+)\n", re.MULTILINE)
    rx_last = re.compile(r"^\s*VLAN\s+MAC\s+(?P<lmac>\S+)\n", re.MULTILINE)

    def execute(self, **kwargs: Any):
        ver = self.cli("show version", cached=True)
        fmatch = self.ensure_search(self.rx_first, ver)
        lmatch = self.ensure_search(self.rx_last, ver)
        return [
            {"first_chassis_mac": fmatch.group("fmac"), "last_chassis_mac": lmatch.group("lmac")}
        ]
