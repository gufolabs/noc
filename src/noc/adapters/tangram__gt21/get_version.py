# ---------------------------------------------------------------------
# Tangram.GT21.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import TangramGT21Profile


class Script(BaseGetVersion[TangramGT21Profile]):
    name = "Tangram.GT21.get_version"
    cache = True

    def execute(self) -> GetVersion:
        platform = "GT21"
        version = "Unknown"

        return {"vendor": "Tangram", "platform": platform, "version": version}
