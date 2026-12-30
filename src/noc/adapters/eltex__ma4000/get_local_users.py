# ---------------------------------------------------------------------
# Eltex.MA4000.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem
from noc.core.text import parse_table

from .profile import EltexMA4000Profile


class Script(BaseGetLocalUsers[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        r = []
        t = parse_table(self.cli("show users"), footer=r"system users\.")
        for i in t:
            if i[1] == "15":
                user_class = "superuser"
            elif i[1] == "0":
                user_class = "user"
            else:
                user_class = "operator"
            r.append({"username": i[0], "class": user_class, "is_active": True})
        return cast("list[GetLocalUsersItem]", r)
