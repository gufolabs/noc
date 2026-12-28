# ---------------------------------------------------------------------
# DLink.DxS.get_license
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_license import Any, BaseGetLicense

from .profile import DLinkDxSProfile

# NOC modiles


class Script(BaseGetLicense[DLinkDxSProfile]):
    name = "DLink.DxS.get_license"
    cache = True
    rx_lic = re.compile(r"Device Default License : (?P<license>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> dict[str, Any]:
        try:
            c = self.cli("show dlms license")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        match = self.ensure_search(self.rx_lic, c)
        return {"license": match.group("license")}
