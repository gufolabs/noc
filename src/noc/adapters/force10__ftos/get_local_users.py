# ---------------------------------------------------------------------
# Force10.FTOS.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import Force10FTOSProfile

rx_line = re.compile(r"^username\s+(?P<username>\S+)(?:\s+.*privilege\s+(?P<privilege>\d+))?")


class Script(BaseGetLocalUsers[Force10FTOSProfile]):
    name = "Force10.FTOS.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("show running-config | grep ^username")
        r = []
        for l in data.split("\n"):
            match = rx_line.match(l.strip())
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
