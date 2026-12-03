# ---------------------------------------------------------------------
# Meinberg.LANTIME.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import MeinbergLANTIMEProfile


class Script(BaseGetFQDN[MeinbergLANTIMEProfile]):
    name = "Meinberg.LANTIME.get_fqdn"
    always_prefer = "S"

    def execute_cli(self, **kwargs) -> str:
        return self.cli("uname -n").strip()
