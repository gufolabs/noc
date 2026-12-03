# ---------------------------------------------------------------------
# Brocade.FabricOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import BrocadeFabricOSProfile


class Script(BaseGetConfig[BrocadeFabricOSProfile]):
    name = "Brocade.FabricOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("configshow")
        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
