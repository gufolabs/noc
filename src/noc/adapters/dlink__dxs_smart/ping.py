# ---------------------------------------------------------------------
# DLink.DxS_Smart.ping
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.ping import BasePing, Ping

from .profile import DLinkDxSSmartProfile


class Script(BasePing[DLinkDxSSmartProfile]):
    name = "DLink.DxS_Smart.ping"
    rx_result = re.compile(
        r"^\s*(?P<count>\d+) Packets Transmitted, (?P<success>\d+) "
        r"Packets Received, \d+% Packets Loss",
        re.MULTILINE | re.IGNORECASE,
    )

    def execute_cli(self, address=None, **kwargs: Any) -> Ping:
        if self.is_has_cli:
            cmd = f"ping {address}"
            match = self.rx_result.search(self.cli(cmd))
            if not match:
                raise self.NotSupportedError
            return cast("Ping", {"success": match.group("success"), "count": match.group("count")})
        raise self.NotSupportedError
