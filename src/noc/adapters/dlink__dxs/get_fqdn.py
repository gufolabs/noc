# ---------------------------------------------------------------------
# DLink.DxS.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import DLinkDxSProfile


class Script(BaseGetFQDN[DLinkDxSProfile]):
    name = "DLink.DxS.get_fqdn"

    rx_name = re.compile(r"^System [Nn]ame\s+:(?P<name>.*)$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> str:
        v = self.scripts.get_switch()
        return self.ensure_search(self.rx_name, v).group("name").strip()
