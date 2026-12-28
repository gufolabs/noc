# ---------------------------------------------------------------------
# Qtech.QFC.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import QtechQFCProfile


class Script(BaseGetVersion[QtechQFCProfile]):
    name = "Qtech.QFC.get_version"
    cache = True
    reuse_cli_session = False
    keep_cli_session = False

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        try:
            platform = self.snmp.get("1.3.6.1.4.1.27514.102.0.1")
            sn = self.snmp.get("1.3.6.1.4.1.27514.102.0.3")
            version = self.snmp.get("1.3.6.1.4.1.27514.102.0.2")
        except Exception:
            platform = self.snmp.get("1.3.6.1.4.1.27514.103.0.1")
            sn = self.snmp.get("1.3.6.1.4.1.27514.103.0.3")
            version = self.snmp.get("1.3.6.1.4.1.27514.103.0.2")

        return {
            "vendor": "Qtech",
            "version": version,
            "platform": platform,
            "attributes": {"Serial Number": sn},
        }
