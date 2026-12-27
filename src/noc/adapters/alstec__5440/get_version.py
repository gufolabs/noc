# ---------------------------------------------------------------------
# Alstec.5440.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import Alstec5440Profile


class Script(BaseGetVersion[Alstec5440Profile]):
    name = "Alstec.5440.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("swversion", cached=True)
        return {"vendor": "Alstec", "platform": "ALS-5440", "version": v.strip()}
