# ---------------------------------------------------------------------
# Nortel.BayStack425.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import NortelBayStack425Profile


class Script(BaseGetConfig[NortelBayStack425Profile]):
    name = "Nortel.BayStack425.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show run")
        return self.cleaned_config(config)
