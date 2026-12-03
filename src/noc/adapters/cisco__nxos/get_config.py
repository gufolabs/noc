# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import CiscoNXOSProfile


class Script(BaseGetConfig[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config | no-more")
        config = self.strip_first_lines(config, 3)
        return self.cleaned_config(config)
