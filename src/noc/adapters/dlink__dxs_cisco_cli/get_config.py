# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetConfig[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        config = self.strip_first_lines(config, 3)
        return self.cleaned_config(config)
