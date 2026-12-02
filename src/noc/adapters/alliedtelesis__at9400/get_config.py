# ---------------------------------------------------------------------
# AlliedTelesis.AT9400.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import AlliedTelesisAT9400Profile


class Script(BaseGetConfig[AlliedTelesisAT9400Profile]):
    name = "AlliedTelesis.AT9400.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show config dynamic")
        return self.cleaned_config(config)
