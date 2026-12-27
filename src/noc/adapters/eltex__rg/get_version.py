# ---------------------------------------------------------------------
# Eltex.RG.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import EltexRGProfile


class Script(BaseGetVersion[EltexRGProfile]):
    name = "Eltex.RG.get_version"
    cache = True

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        c = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0])
        version = c.split()[2]
        p = self.snmp.get(mib["SNMPv2-MIB::sysObjectID", 0])
        platform = self.profile.get_platforms(p.split(".")[-1])
        return {"vendor": "Eltex", "platform": platform, "version": version}
