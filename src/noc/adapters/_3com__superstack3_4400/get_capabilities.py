# ----------------------------------------------------------------------
# 3Com.SuperStack3_4400.get_capabilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import _3ComSuperStack34400Profile


class Script(BaseGetCapabilities[_3ComSuperStack34400Profile]):
    name = "3Com.SuperStack3_4400.get_capabilities"

    rx_stp = re.compile(r"stpState\s*:\s+disable")

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has STP enabled
        """
        cmd = self.cli("bridge summary")
        return self.rx_stp.search(cmd) is None
