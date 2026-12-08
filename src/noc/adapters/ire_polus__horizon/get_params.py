# ---------------------------------------------------------------------
# IRE-Polus.Horizon.get_params
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_params import Any, BaseGetDict

from .profile import IREPolusHorizonProfile


class Script(BaseGetDict[IREPolusHorizonProfile]):
    name = "IRE-Polus.Horizon.get_params"

    def execute_cli(self) -> dict[str, Any]:
        return self.http.get(
            "/snapshots/full/config.json",
            json=True,
        )
