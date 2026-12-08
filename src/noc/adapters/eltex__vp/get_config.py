# ---------------------------------------------------------------------
# Eltex.VP.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import EltexVPProfile


class Script(BaseGetConfig[EltexVPProfile]):
    name = "Eltex.VP.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        conf = self.cli("cat /etc/config/cfg.json")
        return self.cleaned_config(conf)
