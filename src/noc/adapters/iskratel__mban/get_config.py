# ---------------------------------------------------------------------
# Iskratel.MBAN.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import IskratelMBANProfile


class Script(BaseGetConfig[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        try:
            config = self.cli("show system config detail")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return self.cleaned_config(config)
