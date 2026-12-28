# ---------------------------------------------------------------------
# Eltex.LTP.get_license
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_license import Any, BaseGetLicense
from noc.core.validators import is_int

from .profile import EltexLTPProfile


class Script(BaseGetLicense[EltexLTPProfile]):
    name = "Eltex.LTP.get_license"

    rx_line = re.compile(r"^\s+(?P<name>.+\S):\s+(?P<inst>\S+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> dict[str, Any]:
        r = {}
        for match in self.rx_line.finditer(self.cli("show license")):
            inst = match.group("inst")
            r[match.group("name")] = int(inst) if is_int(inst) else inst
        return r
