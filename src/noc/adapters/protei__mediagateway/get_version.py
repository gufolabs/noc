# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import ensure_search

from .profile import ProteiMediaGatewayProfile

rx_ver = re.compile(
    r"ProductCode (?P<version>\S+) build.*Hardware type: (?P<platform>\S+)",
    re.MULTILINE | re.DOTALL,
)


class Script(BaseGetVersion[ProteiMediaGatewayProfile]):
    name = "Protei.MediaGateway.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("_version full")
        match = ensure_search(rx_ver, v)
        return {
            "vendor": "Protei",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }
