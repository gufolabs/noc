# ---------------------------------------------------------------------
# Zyxel.DSLAM.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import ZyxelDSLAMProfile


class Script(BaseGetConfig[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        try:
            config = self.cli("show config-0")
        except self.CLISyntaxError:
            try:
                config = self.cli("config show all nopause")
            except self.CLISyntaxError:
                config = self.cli("config print")
        return self.cleaned_config(config)
