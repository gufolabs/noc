# ---------------------------------------------------------------------
# ElectronR.KO01M.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ElectronRKO01MProfile


class Script(BaseGetVersion[ElectronRKO01MProfile]):
    name = "ElectronR.KO01M.get_version"
    cache = True
    reuse_cli_session = False
    keep_cli_session = False

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        platform = self.snmp.get("1.3.6.1.2.1.1.1.0").split()[1]
        sn = self.snmp.get("1.3.6.1.4.1.35419.1.1.1.0")
        version = self.snmp.get("1.3.6.1.4.1.35419.1.1.2.0")
        return {
            "vendor": "Electron",
            "version": version,
            "platform": platform.strip(),
            "attributes": {"Serial Number": sn},
        }
