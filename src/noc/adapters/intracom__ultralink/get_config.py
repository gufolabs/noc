# ---------------------------------------------------------------------
# Intracom.UltraLink.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import IntracomUltraLinkProfile


class Script(BaseGetConfig[IntracomUltraLinkProfile]):
    name = "Intracom.UltraLink.get_config"

    def execute_cli(self, policy: str | None = "r", **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("config show current")
        config = self.strip_first_lines(config, 1)
        return self.cleaned_config(config)
