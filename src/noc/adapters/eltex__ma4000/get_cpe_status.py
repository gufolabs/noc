# ---------------------------------------------------------------------
# Eltex.MA4000.get_cpe_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_cpe_status import BaseGetCPEStatus, GetCPEStatus

from .profile import EltexMA4000Profile


class Script(BaseGetCPEStatus[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_cpe_status"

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
