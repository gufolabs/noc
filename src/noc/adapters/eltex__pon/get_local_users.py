# ---------------------------------------------------------------------
# Eltex.PON.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import EltexPONProfile


class Script(BaseGetLocalUsers[EltexPONProfile]):
    name = "Eltex.PON.get_local_users"

    rx_name = re.compile(r"^(?P<username>\S+)\s+\((?P<privilege>\S+)\)$")

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("user list")
        r = []
        data = data.split("\n")
        for i in range(len(data)):
            name = self.rx_name.search(data[i].strip())
            if name:
                if name.group("privilege"):
                    privilege = name.group("privilege")
                    # privileged operator nonprivileged
                if privilege == "privileged":
                    user_class = "superuser"
                else:
                    user_class = privilege
                r.append(
                    {"username": name.group("username"), "class": user_class, "is_active": True}
                )
        return cast("list[GetLocalUsersItem]", r)
