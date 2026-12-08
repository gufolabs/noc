# ---------------------------------------------------------------------
# Huawei.MA5300.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HuaweiMA5300Profile


class Script(BaseGetConfig[HuaweiMA5300Profile]):
    name = "Huawei.MA5300.get_config"
    reuse_cli_session = False

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        return self.cli("show running-config")
