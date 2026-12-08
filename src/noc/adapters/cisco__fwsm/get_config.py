# ---------------------------------------------------------------------
# Cisco.FWSM.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import CiscoFWSMProfile


class Script(BaseGetConfig[CiscoFWSMProfile]):
    name = "Cisco.FWSM.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        if self.access_profile.path:
            context = self.access_profile.path
            context = context.removeprefix("/")
            self.cli(f"changeto context {context}")
        self.cli("terminal pager 0")
        config = self.cli("show running-config")
        return self.cleaned_config(config)
