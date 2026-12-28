# ---------------------------------------------------------------------
# DLink.DxS.get_switch
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import DLinkDxSProfile


class Script(BaseGetConfig[DLinkDxSProfile]):
    name = "DLink.DxS.get_switch"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetConfigItem] | str:
        return self.cli("show switch", cached=True)
