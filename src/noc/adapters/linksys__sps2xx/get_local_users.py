# ---------------------------------------------------------------------
# Linksys.SPS2xx.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import LinksysSPS2xxProfile


class Script(BaseGetLocalUsers[LinksysSPS2xxProfile]):
    name = "Linksys.SPS2xx.get_local_users"

    rx_name = re.compile(
        r"^username\s+(?P<username>\S+)\s+password .* level (?P<privilege>\d+) encrypted$"
    )

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("show running-config")
        r = []
        data = data.split("\n")
        for i in range(len(data)):
            name = self.rx_name.match(data[i].strip())
            if name:
                privilege = name.group("privilege")
                if privilege == "15":
                    user_class = "superuser"
                else:
                    user_class = privilege
                r.append(
                    {"username": name.group("username"), "class": user_class, "is_active": True}
                )
        return cast("list[GetLocalUsersItem]", r)
