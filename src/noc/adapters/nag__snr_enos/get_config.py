# ---------------------------------------------------------------------
# NAG.SNR_eNOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import NAGSNReNOSProfile


class Script(BaseGetConfig[NAGSNReNOSProfile]):
    name = "NAG.SNR_eNOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        return self.cleaned_config(config)
