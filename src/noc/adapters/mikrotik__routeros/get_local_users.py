# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import MikroTikRouterOSProfile


class Script(BaseGetLocalUsers[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        return [
            {"username": r["name"], "class": r["group"], "is_active": "X" not in f}
            for n, f, r in self.cli_detail("/user print detail without-paging")
        ]
