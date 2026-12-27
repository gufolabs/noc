# ---------------------------------------------------------------------
# f5.BIGIP.get_license
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_license import Any, BaseGetLicense

from .profile import f5BIGIPProfile

# NOC modiles


class Script(BaseGetLicense[f5BIGIPProfile]):
    name = "f5.BIGIP.get_license"
    cache = True

    rx_lic = re.compile(r"^(.+?)\s+(\d+)$")

    def execute(self, **kwargs: Any) -> dict[str, Any]:
        v = self.cli("b version")
        _, v = v.split("Enabled Features:\n")
        r = {}
        for line in v.splitlines():
            line = line.strip()
            if not line:
                continue
            match = self.rx_lic.match(line)
            if match:
                r[match.group(1)] = int(match.group(2))
            else:
                r[line] = True
        return r
