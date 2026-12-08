# ---------------------------------------------------------------------
# AlliedTelesis.AT8000S.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# coded by azhur
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import AlliedTelesisAT8000SProfile


class Script(BaseGetConfig[AlliedTelesisAT8000SProfile]):
    name = "AlliedTelesis.AT8000S.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        return self.cleaned_config(config)
