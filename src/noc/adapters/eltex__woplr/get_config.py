# ---------------------------------------------------------------------
# Eltex.WOPLR.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2024-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import EltexWOPLRProfile


class Script(BaseGetConfig[EltexWOPLRProfile]):
    name = "Eltex.WOPLR.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        c = self.cli("show-config")
        return self.cleaned_config(c)
