# ---------------------------------------------------------------------
# DLink.DVG.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import DLinkDVGProfile


class Script(BaseGetConfig[DLinkDVGProfile]):
    name = "DLink.DVG.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("cat /tmp/etc/default/config.json\n")
        return self.cleaned_config(config)
