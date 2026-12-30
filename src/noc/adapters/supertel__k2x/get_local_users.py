# ---------------------------------------------------------------------
# Supertel.K2X.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import SupertelK2XProfile


class Script(BaseGetLocalUsers[SupertelK2XProfile]):
    name = "Supertel.K2X.get_local_users"

    rx_users = re.compile(r"(?P<name>\S+)\s+(?P<privilege>\d+)", re.MULTILINE)

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        cmd = "show users accounts"
        r = []
        for match in self.rx_users.finditer(self.cli(cmd)):
            user = match.group("name")
            privilege = match.group("privilege")
            user_class = "operator"
            if privilege == "15":
                user_class = "superuser"
            r.append({"username": user, "class": user_class, "is_active": True})
        return cast("list[GetLocalUsersItem]", r)
