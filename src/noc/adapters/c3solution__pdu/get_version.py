# ----------------------------------------------------------------------
# C3Solution.PDU.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import C3SolutionPDUProfile


class Script(BaseGetVersion[C3SolutionPDUProfile]):
    name = "C3Solution.PDU.get_version"
    cache = True

    def execute_snmp(self, **kwargs) -> GetVersion:
        return {"vendor": "C3Solution", "platform": "RPDU A", "version": "1.5.2"}
