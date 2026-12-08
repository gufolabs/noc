# ---------------------------------------------------------------------
# Alstec.24xx.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import Alstec24xxProfile


class Script(BaseGetConfig[Alstec24xxProfile]):
    name = "Alstec.24xx.get_config"
    cache = True

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config", cached=True)
        return self.cleaned_config(config)
