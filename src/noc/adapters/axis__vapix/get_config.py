# ---------------------------------------------------------------------
# Axis.VAPIX.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import AxisVAPIXProfile


class Script(BaseGetConfig[AxisVAPIXProfile]):
    name = "Axis.VAPIX.get_config"
    cache = True

    def execute(self, **kwargs) -> list[GetConfigItem] | str:
        return self.profile.get_list(self)
