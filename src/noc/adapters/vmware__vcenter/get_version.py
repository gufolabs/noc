# ---------------------------------------------------------------------
# VMWare.vCenter.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import IGetVersion

from ..vim import VIMScript


class Script(VIMScript):
    name = "VMWare.vCenter.get_version"
    cache = True
    interface = IGetVersion

    def execute_cli(self, **kwargs: Any) -> dict[str, Any]:
        v = self.vim.content.about
        return {
            "vendor": "VMWare",
            "platform": str(v.name),
            "version": v.version,
        }
