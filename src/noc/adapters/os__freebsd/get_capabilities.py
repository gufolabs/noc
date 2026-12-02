# ---------------------------------------------------------------------
# OS.FreeBSD.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.igetcapabilities import BaseGetCapabilities

from .profile import OSFreeBSDProfile


class Script(BaseGetCapabilities[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_capabilities"

    @false_on_cli_error
    def has_lldp_cli(self):
        """
        Check box has lldpd or ladvd daemon enabled
        """
        return bool(self.cli("/usr/bin/pgrep lldpd") or self.cli("/usr/bin/pgrep ladvd"))
