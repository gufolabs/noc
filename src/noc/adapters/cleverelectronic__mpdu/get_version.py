# ----------------------------------------------------------------------
# CleverElectronic.MPDU.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import CleverElectronicMPDUProfile


class Script(BaseGetVersion[CleverElectronicMPDUProfile]):
    name = "CleverElectronic.MPDU.get_version"
    cache = True

    def execute_snmp(self, **kwargs) -> GetVersion:
        platform = self.snmp.get("1.3.6.1.4.1.30966.8.1.1.2.0")
        return {"vendor": "Clever Electronic", "platform": platform.strip(), "version": "1"}
