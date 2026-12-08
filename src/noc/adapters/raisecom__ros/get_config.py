# ---------------------------------------------------------------------
# Raisecom.ROS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import RaisecomROSProfile


class Script(BaseGetConfig[RaisecomROSProfile]):
    name = "Raisecom.ROS.get_config"

    def execute_cli(self, policy="r") -> list[GetConfigItem] | str:
        assert policy in ("r", "s")
        if policy == "s":
            config = self.cli("show startup-config")
        else:
            config = self.cli("show running-config")
        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
