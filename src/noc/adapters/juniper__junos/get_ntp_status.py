# ---------------------------------------------------------------------
# Juniper.JUNOS.get_license
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_ntp_status import BaseGetNTPStatus, GetNTPStatus

from .profile import JuniperJUNOSProfile


class Script(BaseGetNTPStatus[JuniperJUNOSProfile]):
    name = "Juniper.JUNOS.get_ntp_status"

    rx_line = re.compile(
        r"^(?P<status> |x|\.|-|\+|#|\*|o)(?P<address>\S+)\s+(?P<refid>\S+)\s+\S+\s+(?P<stratum>\d+)\s+(?P<peer_type>\S+)(\s+\S+){6}$",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetNTPStatus]:
        r = []
        for match in self.rx_line.finditer(self.cli("show ntp associations")):
            assoc_status = match.group("status")
            assoc_address = match.group("address")
            assoc_refid = match.group("refid")
            assoc_stratum = match.group("stratum")

            assoc = {
                "name": assoc_address,
                "address": assoc_address,
                "stratum": assoc_stratum,
                "ref_id": assoc_refid,
            }

            if assoc_status in (" ", "x", ".", "-"):
                assoc["status"] = "unknown"
                assoc["is_synchronized"] = False
            elif assoc_status == "+":
                assoc["status"] = "selected"
                assoc["is_synchronized"] = False
            elif assoc_status in ("#", "*", "o"):
                assoc["status"] = "master"
                assoc["is_synchronized"] = True

            r.append(assoc)
        return cast("list[GetNTPStatus]", r)
