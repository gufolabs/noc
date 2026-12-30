# ---------------------------------------------------------------------
# SKS.SKS.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import SKSSKSProfile


class Script(BaseGetConfig[SKSSKSProfile]):
    name = "SKS.SKS.get_config"

    def execute_cli(self, policy="r", **kwargs: Any) -> list[GetConfigItem] | str:
        assert policy in ("r", "s")

        config, e1_error = None, False
        if policy == "r":
            try:
                config = self.cli("show running-config")
            except self.CLIOperationError:
                e1_error = True
        if policy == "s" or not config:
            try:
                config = self.cli("show startup-config")
            except self.CLISyntaxError:
                config = self.cli("show configuration")
        r = [{"name": "main", "config": self.cleaned_config(config)}]
        if e1_error:
            r.append(
                {
                    "name": "error",
                    "config": "%LCLI-W-E1MESSAGE: E1 units are not yet updated, cannot show running config",
                }
            )

        return cast("list[GetConfigItem] | str", r)
