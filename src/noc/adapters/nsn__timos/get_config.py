# ----------------------------------------------------------------------
# NSN.TIMOS.get_config
# ----------------------------------------------------------------------
# NSN.TIMOS.get_config
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import cast

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import NSNTIMOSProfile


class Script(BaseGetConfig[NSNTIMOSProfile]):
    name = "NSN.TIMOS.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        configs = []

        conf = {}
        conf["name"] = "admin display"
        conf["config"] = self.cli("admin display")
        conf["config"] = self.strip_first_lines(conf["config"], 6)
        conf["config"] = self.cleaned_config(conf["config"])
        configs.append(conf)

        conf = {}
        conf["name"] = "show bof"
        conf["config"] = self.cli("show bof")
        conf["config"] = self.cleaned_config(conf["config"])
        configs.append(conf)

        conf = {}
        conf["name"] = "li"
        # 7705 SAR-X dont have this command
        with suppress(self.CLISyntaxError):
            self.cli("configure li")
            conf["config"] = self.cli("info")
            conf["config"] = self.cleaned_config(conf["config"])
            self.cli("exit")
            configs.append(conf)

        return cast("list[GetConfigItem] | str", configs)
