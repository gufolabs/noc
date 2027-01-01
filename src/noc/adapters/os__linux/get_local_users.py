# ---------------------------------------------------------------------
# OS.Linux.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import OSLinuxProfile


class Script(BaseGetLocalUsers[OSLinuxProfile]):
    name = "OS.Linux.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("cat /etc/passwd")
        r = []
        data = data.split("\n")
        for s in data:
            u = s.split(":")
            if len(u) > 3:
                name = u[0]
                user_id = int(u[2])
                if user_id == 0:
                    user_class = "superuser"
                elif user_id < 1000:
                    user_class = "system"
                else:
                    user_class = "operator"
                r.append({"username": name, "class": user_class, "is_active": True})
        if not r:
            msg = "Not implemented"
            raise Exception(msg)
        return cast("list[GetLocalUsersItem]", r)
