# ---------------------------------------------------------------------
# TFortis.PSW.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import TFortisPSWProfile


class Script(BaseGetConfig[TFortisPSWProfile]):
    name = "TFortis.PSW.get_config"

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        self.http.post("/savesett.shtml", "save=Create%20a%20file")
        config = self.http.get("/PSW_settings_backup.bak")
        return self.cleaned_config(config)
