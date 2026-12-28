# ---------------------------------------------------------------------
# Huawei.MA5600T.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HuaweiMA5600TProfile


class Script(BaseGetConfig[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_config"

    def execute_cli(self, policy: str | None = "r", **kwargs) -> list[GetConfigItem] | str:
        assert policy in ("r", "s")
        try:
            if policy == "s":
                config = self.cli("display saved-configuration")
            else:
                config = self.cli("display current-configuration")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return self.cleaned_config(config)
