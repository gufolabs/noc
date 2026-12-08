# ---------------------------------------------------------------------
# Huawei.VRP3.get_config
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import HuaweiVRP3Profile


class Script(BaseGetConfig[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        self.cli("no monitor")
        with self.configure():
            try:
                config = self.cli("show running-config")
            except self.CLISyntaxError as e:
                # MA5600 V100R011(MA5605) Version
                raise self.NotSupportedError from e
            config = self.strip_first_lines(config, 3)
        return self.cleaned_config(config)
