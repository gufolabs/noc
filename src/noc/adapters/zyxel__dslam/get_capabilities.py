# ---------------------------------------------------------------------
# Zyxel.DSLAM.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import ZyxelDSLAMProfile


class Script(BaseGetCapabilities[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_capabilities"

    rx_stp_active = re.compile(r"status\s+:\s+enabled", re.MULTILINE)

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has stp enabled
        """
        r = self.cli("switch rstp show", cached=True)
        return bool(self.rx_stp_active.search(r))
