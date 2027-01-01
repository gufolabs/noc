# ---------------------------------------------------------------------
# DLink.DxS_Cisco_CLI.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import DLinkDxSCiscoCLIProfile


class Script(BaseGetLocalUsers[DLinkDxSCiscoCLIProfile]):
    name = "DLink.DxS_Cisco_CLI.get_local_users"
    rx_line = re.compile(
        r"^username (?P<username>\S+) password( \d)? \S+\nusername \S+ "
        r"privilege (?P<privilege>\d+)$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("show run | i username")):
            privilege = match.group("privilege")
            if privilege == "15":
                user_class = "superuser"
            else:
                user_class = "operator"
            r.append({"username": match.group("username"), "class": user_class, "is_active": True})
        return cast("list[GetLocalUsersItem]", r)
