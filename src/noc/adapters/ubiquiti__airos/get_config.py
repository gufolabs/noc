# ---------------------------------------------------------------------
# Ubiquiti.AirOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import UbiquitiAirOSProfile


class Script(BaseGetConfig[UbiquitiAirOSProfile]):
    name = "Ubiquiti.AirOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("cat /tmp/system.cfg")
        return self.cleaned_config(config)
