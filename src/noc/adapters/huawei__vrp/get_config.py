# ---------------------------------------------------------------------
# Huawei.VRP.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HuaweiVRPProfile


class Script(BaseGetConfig[HuaweiVRPProfile]):
    name = "Huawei.VRP.get_config"

    def execute_cli(self, policy: str | None = "r", **kwargs) -> list[GetConfigItem] | str:
        self.cli("undo terminal monitor", ignore_errors=True)
        assert policy in ("r", "s")
        if policy == "s":
            config = self.cli("display saved-configuration")
        else:
            config = self.cli("display current-configuration")
        config = self.profile.clean_spaces(config)
        return self.cleaned_config(config)
