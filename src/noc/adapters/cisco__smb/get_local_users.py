# ----------------------------------------------------------------------
# Cisco.SMB.get_local_users
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import CiscoSMBProfile


class Script(BaseGetLocalUsers[CiscoSMBProfile]):
    name = "Cisco.SMB.get_local_users"
    rx_line = re.compile(r"^\s*(?P<username>\S+)\s+(?P<privilege>\d+)")

    def execute_cli(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("show user accounts")
        r = []
        for ll in data.split("\n"):
            match = self.rx_line.match(ll.strip())
            if match:
                user_class = "operator"
                privilege = match.group("privilege")
                if privilege:
                    if privilege == "15":
                        user_class = "superuser"
                    else:
                        user_class = privilege
                r.append(
                    {"username": match.group("username"), "class": user_class, "is_active": True}
                )
        return cast("list[GetLocalUsersItem]", r)
