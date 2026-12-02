# ---------------------------------------------------------------------
# Mellanox.Cumulus.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import MellanoxCumulusProfile


class Script(BaseGetConfig[MellanoxCumulusProfile]):
    name = "Mellanox.Cumulus.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("net show configuration commands")
        return self.cleaned_config(config)
