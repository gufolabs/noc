# ---------------------------------------------------------------------
# Eltex.LTP16N.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import EltexLTP16NProfile


class Script(BaseGetConfig[EltexLTP16NProfile]):
    name = "Eltex.LTP16N.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        return self.cleaned_config(config)
