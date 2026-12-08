# ---------------------------------------------------------------------
# Aruba.ArubaOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import ArubaArubaOSProfile


class Script(BaseGetConfig[ArubaArubaOSProfile]):
    name = "Aruba.ArubaOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        v = self.cli("show running-config")
        if v.startswith("Building "):
            # Strip "Building configuration\n\n"
            v = self.strip_first_lines(v, 2)
        return v
