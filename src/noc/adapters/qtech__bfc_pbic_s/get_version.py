# ---------------------------------------------------------------------
# Qtech.BFC_PBIC_S.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import QtechBFCPBICSProfile


class Script(BaseGetVersion[QtechBFCPBICSProfile]):
    name = "Qtech.BFC_PBIC_S.get_version"
    cache = True
    reuse_cli_session = False
    keep_cli_session = False

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        o = self.snmp.get("1.3.6.1.2.1.1.1.0")
        o = o.split()
        platform = o[0]
        if len(o) == 3:
            version = f"{o[1]}{o[2]}"
        else:
            version = "None"
        vendor = "Qtech"
        if "KUB" in platform:
            vendor = "Ttronics"
        return {"vendor": vendor, "version": version, "platform": platform}
