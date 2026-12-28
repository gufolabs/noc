# ---------------------------------------------------------------------
# Eltex.VP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexVPProfile


class Script(BaseGetVersion[EltexVPProfile]):
    name = "Eltex.VP.get_version"
    cache = True

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        version = self.cli("cat /etc/version")
        if version:
            version = version.replace("\n", "")
        return {"vendor": "Eltex", "platform": "VP", "version": version}
