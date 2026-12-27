# ---------------------------------------------------------------------
# Juniper.JUNOS.get_license
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_license import Any, BaseGetLicense

from .profile import JuniperJUNOSProfile


class Script(BaseGetLicense[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_license"

    rx_line = re.compile(r"^  (?P<name>\S+)\s+\d+\s+(?P<inst>[1-9]\d*)\s+\d+\s+\S+", re.MULTILINE)

    def execute(self, **kwargs: Any) -> dict[str, Any]:
        r = {}
        for match in self.rx_line.finditer(self.cli("show system license")):
            r[match.group("name")] = int(match.group("inst"))
        return r
