# ---------------------------------------------------------------------
# Eltex.ESR.get_system
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import EltexESRProfile


class Script(BaseGetConfig[EltexESRProfile]):
    name = "Eltex.ESR.get_system"
    cache = True

    def execute(self) -> list[GetConfigItem] | str:
        return self.cli("show system", cached=True)
