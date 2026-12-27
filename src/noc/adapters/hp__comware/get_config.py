# ---------------------------------------------------------------------
# HP.Comware.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HPComwareProfile


class Script(BaseGetConfig[HPComwareProfile]):
    name = "HP.Comware.get_config"

    def to_reuse_cli_session(self):
        if self.is_bad_release:
            return False
        return self.reuse_cli_session

    def execute_cli(self, policy="r", **kwargs: Any) -> list[GetConfigItem] | str:
        assert policy in ("r", "s")
        self.cli("undo terminal monitor")
        config = self.cli("display current-configuration")
        config = self.profile.clean_spaces(config)
        return self.cleaned_config(config)
