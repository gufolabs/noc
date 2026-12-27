# ---------------------------------------------------------------------
# Ttronics.KUB.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import TtronicsKUBProfile


class Script(BaseGetVersion[TtronicsKUBProfile]):
    name = "Ttronics.KUB.get_version"
    cache = True
    reuse_cli_session = False
    keep_cli_session = False

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        o = self.snmp.get("1.3.6.1.2.1.1.1.0")
        platform, version, _ = o.split(None, 2)
        return {"vendor": "Ttronics", "version": version, "platform": platform}
