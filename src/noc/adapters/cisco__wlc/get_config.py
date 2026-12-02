# ---------------------------------------------------------------------
# Cisco.WLC.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import CiscoWLCProfile


class Script(BaseGetConfig[CiscoWLCProfile]):
    name = "Cisco.WLC.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show run-config commands")
        return self.cleaned_config(config)
