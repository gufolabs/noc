# ---------------------------------------------------------------------
# HP.Comware.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import HPComwareProfile


class Script(BaseGetLocalUsers[HPComwareProfile]):
    name = "HP.Comware.get_local_users"

    rx_line = re.compile(
        r"^\s*The contents of local user (?P<username>\S+):\n"
        r"^\s*State:\s+(?P<state>\S+).*?\n"
        r"(^\s*Idle-cut:.*?\n)?"
        r"(^\s*ServiceType:.*?\n)?"
        r"(^\s*Access-limit:.*?\n)?"
        r"(^\s*Bind location:.*?\n)?"
        r"(^\s*Vlan ID:.*?\n)?"
        r"(^\s*IP address:.*?\n)?"
        r"(^\s*MAC address:.*?\n)?"
        r"(^\s*User-group:\s+\S+\n)?"
        r"(^\s*Bind attributes:.*?\n)?"
        r"(^\s*Authorization attributes:.*?\n)?"
        r"^\s*User Privilege:\s+(?P<privilege>\d+)\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        return [
            {
                "username": match.group("username"),
                "class": {"3": "superuser", "2": "operator", "1": "operator"}[
                    match.group("privilege")
                ],
                "is_active": (match.group("state") == "Active"),
            }
            for match in self.rx_line.finditer(self.cli("display local-user"))
        ]
