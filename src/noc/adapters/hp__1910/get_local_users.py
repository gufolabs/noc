# ---------------------------------------------------------------------
# HP.1910.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import HP1910Profile


class Script(BaseGetLocalUsers[HP1910Profile]):
    name = "HP.1910.get_local_users"

    rx_name = re.compile(r"^The contents of local user\s+(?P<username>\S+):$")
    rx_status = re.compile(r"^\s+State:\s+(?P<status>\S+)\s*$")
    rx_priv = re.compile(r"^\s+User Privilege:\s+(?P<privilege>\d+)$")

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("display local-user")
        r = []
        data = data.split("\n")
        for i in range(len(data)):
            name = self.rx_name.search(data[i])
            if name:
                i = i + 1
                self.rx_status.search(data[i])
                i = i + 6
                priv = self.ensure_search(self.rx_priv, data[i])
                privilege = priv.group("privilege")
                if privilege == "3":
                    user_class = "superuser"
                else:
                    user_class = privilege
                r.append(
                    {"username": name.group("username"), "class": user_class, "is_active": True}
                )
        return cast("list[GetLocalUsersItem]", r)
