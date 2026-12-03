# ---------------------------------------------------------------------
# DLink.DxS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.igetfqdn import BaseGetFQDN

from .profile import DLinkDxSProfile


class Script(BaseGetFQDN[DLinkDxSProfile]):
    name = "DLink.DxS.get_fqdn"

    rx_name = re.compile(r"^System [Nn]ame\s+:(?P<name>.*)$", re.MULTILINE)

    def execute_cli(self) -> str:
        v = self.scripts.get_switch()
        return self.rx_name.search(v).group("name").strip()
