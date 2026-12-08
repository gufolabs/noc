# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import JuniperJUNOSProfile


class Script(BaseGetConfig[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show configuration | display omit")
        return self.cleaned_config(config)
