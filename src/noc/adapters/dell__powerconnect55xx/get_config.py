# ---------------------------------------------------------------------
# Dell.Powerconnect55xx.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import DellPowerconnect55xxProfile


class Script(BaseGetConfig[DellPowerconnect55xxProfile]):
    name = "Dell.Powerconnect55xx.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        return self.cleaned_config(config)
