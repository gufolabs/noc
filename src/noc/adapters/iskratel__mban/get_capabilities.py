# ---------------------------------------------------------------------
# Iskratel.MBAN.get_capabilities_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import IskratelMBANProfile


class Script(BaseGetCapabilities[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_capabilities"

    @false_on_cli_error
    def has_stp_cli(self):
        """
        Check box has stp enabled
        """
        r = self.cli("show stp")
        return "Spanning Tree Protocol : Disabled" not in r
