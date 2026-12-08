# ---------------------------------------------------------------------
# Linksys.SWR.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import LinksysSRWProfile


class Script(BaseGetVersion[LinksysSRWProfile]):
    """
    Try to log in
    """

    name = "Linksys.SRW.get_version"
    requires = []

    def execute_snmp(self, **kwargs) -> GetVersion:
        version = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.10.67108992")
        platform = self.snmp.get("1.3.6.1.2.1.47.1.1.1.1.7.68420352")
        return {"vendor": "Linksys", "version": version, "platform": platform}

    def execute_cli(self, **kwargs) -> GetVersion:
        return {"vendor": "Linksys", "version": "", "platform": "Unknown"}
