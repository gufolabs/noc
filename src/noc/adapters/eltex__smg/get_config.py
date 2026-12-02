# ---------------------------------------------------------------------
# Eltex.SMG.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import EltexSMGProfile


class Script(BaseGetConfig[EltexSMGProfile]):
    name = "Eltex.SMG.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        conf = self.cli("sh")
        conf = self.cli("cat /etc/config/cfg.yaml")
        return self.cleaned_config(conf)
