# ---------------------------------------------------------------------
# Beward.BD.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import BewardBDProfile


class Script(BaseGetLocalUsers[BewardBDProfile]):
    name = "Beward.BD.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        r = []
        res = self.http.get("/cgi-bin/admin/privacy.cgi", use_basic=True)
        for line in res.splitlines()[1:]:
            if not line:
                continue
            r.append({"username": line.split(":")[0], "class": "admin"})  # not API for permission

        return cast("list[GetLocalUsersItem]", r)
