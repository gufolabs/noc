# ---------------------------------------------------------------------
# OS.FreeBSD.get_ntp_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_ntp_status import BaseGetNTPStatus, GetNTPStatus

from .profile import OSFreeBSDProfile


class Script(BaseGetNTPStatus[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_ntp_status"
    cache = True
    rx_line = re.compile(
        r"^(?P<status>[\+\*\- ])(?P<address>\d+\.\d+\.\d+\.\d+)\s+"
        r"(?P<ref_id>\S+)\s+(?P<stratum>\d+)",
        re.MULTILINE,
    )
    status_map = client_map = {" ": "unknown", "-": "sane", "+": "selected", "*": "master"}

    def execute(self, **kwargs: Any) -> list[GetNTPStatus]:
        s = self.cli("ntpq --command=peers -n")
        return cast(
            "list[GetNTPStatus]",
            [
                {
                    "address": match.group("address"),
                    "ref_id": match.group("ref_id"),
                    "stratum": match.group("stratum"),
                    "is_synchronized": match.group("status") == "*",
                    "status": self.status_map[match.group("status")],
                }
                for match in self.rx_line.finditer(s)
            ],
        )
