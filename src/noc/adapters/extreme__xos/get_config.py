# ---------------------------------------------------------------------
# Extreme.XOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import ExtremeXOSProfile


class Script(BaseGetConfig[ExtremeXOSProfile]):
    name = "Extreme.XOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show config")
        return self.cleaned_config(config)
