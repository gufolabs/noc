# ---------------------------------------------------------------------
# IRE-Polus.Horizon.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import IREPolusHorizonProfile


class Script(BaseGetCapabilities[IREPolusHorizonProfile]):
    name = "IRE-Polus.Horizon.get_capabilities"

    def execute_platform_cli(self, caps) -> None:
        crate, cu_slot = self.profile.get_cu_slot(self)
        caps["IRE-Polus | ControlUnit | Location"] = f"{crate}/{cu_slot}"
