# ---------------------------------------------------------------------
# Cisco.1900.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import Cisco1900Profile


class Script(BaseGetConfig[Cisco1900Profile]):
    name = "Cisco.1900.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        return self.cleaned_config(config)
