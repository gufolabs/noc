# ---------------------------------------------------------------------
# DLink.DxS_Industrial_CLI.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import DLinkDxSIndustrialCLIProfile


class Script(BaseGetCapabilities[DLinkDxSIndustrialCLIProfile]):
    name = "DLink.DxS_Industrial_CLI.get_capabilities"

    rx_lldp = re.compile(r"LLDP State\s+: Enabled", re.MULTILINE)

    @false_on_cli_error
    def has_lldp(self):
        """
        Check box has lldp enabled
        """
        cmd = self.cli("show lldp | include State")
        return self.rx_lldp.search(cmd) is not None
