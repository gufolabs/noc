# ---------------------------------------------------------------------
# DCN.DCWL.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import DCNDCWLProfile


class Script(BaseGetCapabilities[DCNDCWLProfile]):
    name = "DCN.DCWL.get_capabilities"
    cache = True

    # devices does not support SNMP

    # def execute_platform(self, caps):
    # if self.match_version(platform__regex="^DCWL*"):
    # caps["CPE | AP"] = True
