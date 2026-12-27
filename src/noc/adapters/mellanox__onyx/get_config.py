# ---------------------------------------------------------------------
# Mellanox.Onyx.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import MellanoxOnyxProfile


class Script(BaseGetConfig[MellanoxOnyxProfile]):
    name = "Mellanox.Onyx.get_config"

    def execute_cli(self, policy="r", **kwargs: Any) -> list[GetConfigItem] | str:
        assert policy in ("r", "s")
        if policy == "s":
            config = self.cli("show configuration")
        else:
            config = self.cli("show configuration running")
        return self.cleaned_config(config)
