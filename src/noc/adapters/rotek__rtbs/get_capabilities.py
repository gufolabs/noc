# ---------------------------------------------------------------------
# Rotek.RTBS.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import RotekRTBSProfile


class Script(BaseGetCapabilities[RotekRTBSProfile]):
    name = "Rotek.RTBS.get_capabilities"
    cache = True

    # def execute_platform(self, caps):
    # if self.match_version(platform__regex="^WILI*"):
    # caps["CPE | AP"] = True
