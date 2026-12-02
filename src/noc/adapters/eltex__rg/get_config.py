# ---------------------------------------------------------------------
# Eltex.RG.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import EltexRGProfile


class Script(BaseGetConfig[EltexRGProfile]):
    name = "Eltex.RG.get_config"

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        try:
            config = self.cli("tail -n +1 /tmp/etc/config/cert/* /tmp/etc/config/*")
        except self.CLISyntaxError as e:
            msg = "Permission denied"
            raise self.NotSupportedError(msg) from e
        return self.cleaned_config(config)
