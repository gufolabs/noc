# ----------------------------------------------------------------------
# Juniper.EX2500.get_config
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import JuniperEX2500Profile


class Script(BaseGetConfig[JuniperEX2500Profile]):
    name = "Juniper.EX2500.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show active-config")
        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
