# ---------------------------------------------------------------------
# Zyxel.ZyNOSv2.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import ZyxelZyNOSv2Profile


class Script(BaseGetConfig[ZyxelZyNOSv2Profile]):
    name = "Zyxel.ZyNOSv2.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("fm cat init")
        return self.cleaned_config(config)
