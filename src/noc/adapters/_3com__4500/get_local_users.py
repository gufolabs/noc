# ---------------------------------------------------------------------
# 3Com.4500.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import _3Com4500Profile


class Script(BaseGetLocalUsers[_3Com4500Profile]):
    name = "3Com.4500.get_local_users"

    rx_name = re.compile(r"^\S+\s+The contents of local user\s+(?P<username>\S+):$", re.MULTILINE)
    rx_status = re.compile(r"^\s+State:\s+(?P<status>\S+)")
    rx_priv = re.compile(r"^\s+User Privilege:\s+(?P<privilege>\d+)$")

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("display local-user")
        r = []
        data = data.split("\n")
        for i in range(len(data)):
            name = self.rx_name.search(data[i])
            if name:
                i = i + 1
                stat = self.ensure_search(self.rx_status, data[i])
                status = bool(stat.group("status") == "Active")
                i = i + 10
                priv = self.rx_priv.search(data[i])
                if priv:
                    privilege = priv.group("privilege")
                else:
                    privilege = ""
                if privilege == "3":
                    user_class = "superuser"
                else:
                    user_class = privilege
                r.append(
                    {"username": name.group("username"), "class": user_class, "is_active": status}
                )
        return cast("list[GetLocalUsersItem]", r)
