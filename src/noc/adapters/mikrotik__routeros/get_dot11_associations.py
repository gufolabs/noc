# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_dot11_associations
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_dot11_associations import (
    BaseGetDot11Associations,
    GetDot11AssociationsItem,
)

from .profile import MikroTikRouterOSProfile


class Script(BaseGetDot11Associations[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_dot11_associations"

    def execute(self, interface=None, **kwargs: Any) -> list[GetDot11AssociationsItem]:
        cmd = "/interface wireless registration-table print stats without-paging"
        if interface is not None:
            cmd += f" where interface={interface}"
        try:
            v = self.cli_detail(cmd)
        except self.CLISyntaxError:
            return []
        return [{"mac": r["mac-address"], "ip": r["last-ip"].split()[0]} for n, f, r in v]
