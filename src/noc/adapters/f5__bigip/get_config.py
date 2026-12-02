# ---------------------------------------------------------------------
# f5.BIGIP.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import f5BIGIPProfile


class Script(BaseGetConfig[f5BIGIPProfile]):
    name = "f5.BIGIP.get_config"
    CLI_TIMEOUT = 60

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("list")
        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
