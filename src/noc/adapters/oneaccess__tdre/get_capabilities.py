# ---------------------------------------------------------------------
# OneAccess.TDRE.get_capabilities_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import OneAccessTDREProfile


class Script(BaseGetCapabilities[OneAccessTDREProfile]):
    name = "OneAccess.TDRE.get_capabilities"

    def execute_platform_cli(self, caps) -> None:
        np = len(self.scripts.get_sla_probes())
        caps["OneAccess | IP | SLA | Probes"] = np
