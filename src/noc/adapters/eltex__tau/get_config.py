# ---------------------------------------------------------------------
# Eltex.TAU.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import EltexTAUProfile


class Script(BaseGetConfig[EltexTAUProfile]):
    name = "Eltex.TAU.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        if self.is_tau4:
            c = self.cli("cat /etc/config/cfg.yaml", cached=True)
        elif self.is_tau8:
            c = self.cli("cat /etc/config/*", cached=True)
        else:
            c = self.cli("cat /tmp/etc/config/cfg.yaml")
        return self.cleaned_config(c)
