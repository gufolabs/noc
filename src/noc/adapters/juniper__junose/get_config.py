# ---------------------------------------------------------------------
# Juniper.JUNOSe.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import cast

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import JuniperJUNOSeProfile


class Script(BaseGetConfig[JuniperJUNOSeProfile]):
    """
    Junos.JUNOSe.get_config
    """

    name = "Juniper.JUNOSe.get_config"
    rx_service = re.compile(r"^(?P<service>\w+\.mac)", re.MULTILINE)

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:  # Get configuration
        try:
            config = self.cli("show running-configuration")
        except self.CLISyntaxError:
            config = self.cli("show configuration")
        configs = [{"name": "config", "config": self.cleaned_config(config)}]
        # Get services
        self.cli("terminal width 200")
        r = self.cli("show service-management service-definition brief | include True")
        configs.extend(
            {"name": f"service {s}", "config": self.cleaned_config(self.cli(f"more {s}"))}
            for s in self.rx_service.findall(r)
        )
        return cast("list[GetConfigItem] | str", configs)
