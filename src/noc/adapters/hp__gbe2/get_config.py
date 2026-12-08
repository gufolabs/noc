# ---------------------------------------------------------------------
# HP.GbE2.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HPGbE2Profile


class Script(BaseGetConfig[HPGbE2Profile]):
    name = "HP.GbE2.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("/cfg/dump")
        self.cli("/")
        return self.cleaned_config(config)
