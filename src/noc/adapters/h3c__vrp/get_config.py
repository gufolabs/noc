# ---------------------------------------------------------------------
# H3C.VRP.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import H3CVRPProfile


class Script(BaseGetConfig[H3CVRPProfile]):
    name = "H3C.VRP.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        self.cli("undo terminal monitor")
        config = self.cli("display current-configuration")
        config = self.profile.clean_spaces(config)
        return self.cleaned_config(config)
