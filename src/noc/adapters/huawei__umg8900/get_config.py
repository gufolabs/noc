# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HuaweiUMG8900Profile


class Script(BaseGetConfig[HuaweiUMG8900Profile]):
    name = "Huawei.UMG8900.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        config = self.cli("dsp cfg;")
        return self.cleaned_config(config)
