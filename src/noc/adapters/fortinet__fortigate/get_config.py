# ---------------------------------------------------------------------
# Fortinet.Fortigate.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import FortinetFortigateProfile


class Script(BaseGetConfig[FortinetFortigateProfile]):
    name = "Fortinet.Fortigate.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show")
        config = self.strip_first_lines(config, 4)
        return self.cleaned_config(config)
