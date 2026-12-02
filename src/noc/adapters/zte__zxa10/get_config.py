# ---------------------------------------------------------------------
# ZTE.ZXA10.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import ZTEZXA10Profile


class Script(BaseGetConfig[ZTEZXA10Profile]):
    name = "ZTE.ZXA10.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        if "!<mim>" in config:  # Found in C620/C650
            config = self.strip_first_lines(config, 5)
        else:
            config = self.strip_first_lines(config, 3)
        return self.cleaned_config(config)
