# ----------------------------------------------------------------------
# 3Com.4500.get_config
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import _3Com4500Profile


class Script(BaseGetConfig[_3Com4500Profile]):
    name = "3Com.4500.get_config"
    cache = True

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("display current-configuration", cached=True)
        return self.cleaned_config(config)
