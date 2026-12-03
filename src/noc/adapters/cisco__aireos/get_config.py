# ---------------------------------------------------------------------
# Cisco.AireOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import CiscoAireOSProfile


class Script(BaseGetConfig[CiscoAireOSProfile]):
    name = "Cisco.AireOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        version = self.scripts.get_version()["version"]
        v = int(version.split(".")[0])
        if v >= 5:
            config = self.cli("show run-config commands")
        else:
            config = self.cli("show running-config")
        return self.cleaned_config(config)
