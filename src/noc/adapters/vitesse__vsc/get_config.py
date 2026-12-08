# ---------------------------------------------------------------------
# Vitesse.VSC.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import VitesseVSCProfile


class Script(BaseGetConfig[VitesseVSCProfile]):
    name = "Vitesse.VSC.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config")
        # Remove "Building configuration..." line
        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
