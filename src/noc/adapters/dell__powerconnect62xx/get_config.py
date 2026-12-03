# ---------------------------------------------------------------------
# Dell.Powerconnect62xx.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import DellPowerconnect62xxProfile


class Script(BaseGetConfig[DellPowerconnect62xxProfile]):
    name = "Dell.Powerconnect62xx.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        config = self.strip_first_lines(config, 5)
        return self.cleaned_config(config)
