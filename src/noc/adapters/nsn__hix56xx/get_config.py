# ---------------------------------------------------------------------
# NSN.hiX56xx.get_config
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import NSNhiX56xxProfile


class Script(BaseGetConfig[NSNhiX56xxProfile]):
    name = "NSN.hiX56xx.get_config"

    def execute_cli(self, policy: str | None = "r", **kwargs) -> list[GetConfigItem] | str:
        assert policy in ("r", "s")
        if policy == "s":
            config = self.cli("show startup-config")
        else:
            config = self.cli("show running-config")
        config = self.strip_first_lines(config, 2)
        return self.cleaned_config(config)
