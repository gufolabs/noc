# ---------------------------------------------------------------------
# Eltex.ESR.get_system
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_config import BaseGetConfig, GetConfigItem

from .profile import EltexESRProfile


class Script(BaseGetConfig[EltexESRProfile]):
    name = "Eltex.ESR.get_system"
    cache = True

    def execute(self, **kwargs: Any) -> list[GetConfigItem] | str:
        return self.cli("show system", cached=True)
