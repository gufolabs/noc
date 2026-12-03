# ---------------------------------------------------------------------
# AlliedTelesis.AT8500.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import AlliedTelesisAT8500Profile


class Script(BaseGetConfig[AlliedTelesisAT8500Profile]):
    name = "AlliedTelesis.AT8500.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:  # self.cli("terminal datadump")
        config = self.cli("show config dynamic")
        return self.cleaned_config(config)
