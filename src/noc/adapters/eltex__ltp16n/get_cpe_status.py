# ---------------------------------------------------------------------
# Eltex.LTP16N.get_cpe_status
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_cpe_status import BaseGetCPEStatus, GetCPEStatus

from .profile import EltexLTP16NProfile


class Script(BaseGetCPEStatus[EltexLTP16NProfile]):
    name = "Eltex.LTP16N.get_cpe_status"

    def execute_cli(self, **kwargs) -> list[GetCPEStatus]:
        return [
            {
                "interface": x["interface"],
                "oper_status": x["status"] == "active",
                "local_id": x["id"],
                "global_id": x["global_id"],
            }
            for x in self.scripts.get_cpe()
        ]

    def execute_snmp(self, **kwargs) -> list[GetCPEStatus]:
        return [
            {
                "interface": x["interface"],
                "oper_status": x["status"] == "active",
                "local_id": x["id"],
                "global_id": x["global_id"],
            }
            for x in self.scripts.get_cpe()
        ]
