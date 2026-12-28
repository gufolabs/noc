# ---------------------------------------------------------------------
# Qtech.QSW2800.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import QtechQSW2800Profile


class Script(BaseGetConfig[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_config"

    def execute_cli(self, policy: str | None = "r", **kwargs) -> list[GetConfigItem] | str:
        assert policy in ("r", "s")
        if policy == "s":
            config = self.cli("show startup-config")
        else:
            config = self.cli("show running-config")
        return self.cleaned_config(config)
