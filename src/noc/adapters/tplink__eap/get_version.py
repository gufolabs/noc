# ---------------------------------------------------------------------
# TPLink.EAP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import TPLinkEAPProfile


class Script(BaseGetVersion[TPLinkEAPProfile]):
    name = "TPLink.EAP.get_version"
    cache = True

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        platform = self.snmp.get("1.3.6.1.4.1.11863.10.1.10.3.0", cached=True)
        version = self.snmp.get("1.3.6.1.4.1.11863.10.1.10.5.0", cached=True)
        return {"vendor": "TPLink", "version": version, "platform": platform}
