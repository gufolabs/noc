# ---------------------------------------------------------------------
# AlliedTelesis.AT8000.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import AlliedTelesisAT8000Profile


class Script(BaseGetConfig[AlliedTelesisAT8000Profile]):
    name = "AlliedTelesis.AT8000.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show config")
        return self.cleaned_config(config)
