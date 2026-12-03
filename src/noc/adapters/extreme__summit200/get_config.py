# ---------------------------------------------------------------------
# Extreme.Summit200.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import ExtremeSummit200Profile


class Script(BaseGetConfig[ExtremeSummit200Profile]):
    name = "Extreme.Summit200.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("show configuration")
        return self.cleaned_config(config)
