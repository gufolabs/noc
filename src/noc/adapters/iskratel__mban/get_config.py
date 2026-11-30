# ---------------------------------------------------------------------
# Iskratel.MBAN.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.script.base import BaseScript
from noc.sa.interfaces.igetconfig import IGetConfig


class Script(BaseScript):
    name = "Iskratel.MBAN.get_config"
    interface = IGetConfig

    def execute_cli(self, **kwargs):
        try:
            config = self.cli("show system config detail")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError() from e
        return self.cleaned_config(config)
