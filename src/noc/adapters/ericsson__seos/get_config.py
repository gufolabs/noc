# ---------------------------------------------------------------------
# Ericsson.SEOS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import EricssonSEOSProfile


class Script(BaseGetConfig[EricssonSEOSProfile]):
    name = "Ericsson.SEOS.get_config"
    cache = True

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show running-config", cached=True)
        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
