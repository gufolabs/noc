# ---------------------------------------------------------------------
# Telecom.FXS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import TelecomFXSProfile


class Script(BaseGetVersion[TelecomFXSProfile]):
    name = "Telecom.FXS.get_version"
    cache = True
    always_prefer = "S"

    def execute_snmp(self, **kwargs) -> GetVersion:
        # mgCommonConfigPOTS
        platform = self.snmp.get("1.3.6.1.4.1.40248.4.1.87")
        # mgCommonConfigSoftwareVersion
        version = self.snmp.get("1.3.6.1.4.1.40248.4.1.85")
        # mgCommonConfigFactoryType
        vendor = self.snmp.get("1.3.6.1.4.1.40248.4.1.88")
        return {
            "vendor": vendor.strip(),
            "platform": platform.strip(),
            "version": version.strip(),
            "attributes": {},
        }
