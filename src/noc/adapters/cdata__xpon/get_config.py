# ---------------------------------------------------------------------
# CData.xPON.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import CDataxPONProfile


class Script(BaseGetConfig[CDataxPONProfile]):
    name = "CData.xPON.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        try:
            config = self.cli("show current-config")
        except self.CLISyntaxError:
            with self.configure():
                config = self.cli("show current-config")
        config = self.strip_first_lines(config, 3)
        return self.cleaned_config(config)
