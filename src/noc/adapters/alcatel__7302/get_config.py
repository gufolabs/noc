# ----------------------------------------------------------------------
# Alcatel.7302.get_config
# Author: scanbox@gmail.com
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import Alcatel7302Profile


class Script(BaseGetConfig[Alcatel7302Profile]):
    name = "Alcatel.7302.get_config"

    CLI_TIMEOUT = 600

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        self.cli("environment inhibit-alarms mode batch terminal-timeout timeout:30")
        config = self.cli("info configure flat")
        return self.cleaned_config(config)
