# ---------------------------------------------------------------------
# OS.FreeBSD.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import OSFreeBSDProfile


class Script(BaseGetLocalUsers[OSFreeBSDProfile]):
    name = "OS.FreeBSD.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("cat /etc/passwd")
        r = []
        data = data.split("\n")
        for s in data:
            if s.startswith("#"):
                continue
            u = s.split(":")
            if len(u) > 3:
                name = u[0]
                user_id = int(u[2])
                user_gid = int(u[3])
                if user_id == 0:
                    user_class = "superuser"
                elif user_id > 1000 and user_id < 65534:
                    if user_gid == 0:
                        user_class = "operator"
                    else:
                        user_class = "user"
                else:
                    continue
                r.append({"username": name, "class": user_class, "is_active": True})
        if not r:
            msg = "Not implemented"
            raise Exception(msg)
        return cast("list[GetLocalUsersItem]", r)
