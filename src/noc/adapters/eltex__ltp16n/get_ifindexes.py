# ---------------------------------------------------------------------
# Eltex.LTP16N.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_ifindexes import Any, BaseGetIfindexes

from .profile import EltexLTP16NProfile


class Script(BaseGetIfindexes[EltexLTP16NProfile]):
    name = "Eltex.LTP16N.get_ifindexes"
    cache = True
    requires = []

    def execute_snmp(self, **kwargs) -> dict[str, Any]:
        ifname = {}
        for oid, v in self.snmp.getnext("1.3.6.1.2.1.2.2.1.2", cached=True):
            sindex = oid[len("1.3.6.1.2.1.2.2.1.2") + 1 :]

            if v.split(" ")[0] == "Front-port" or v.split(" ")[0] == "PON-port":
                ifname[v.lower()] = sindex
        return ifname
