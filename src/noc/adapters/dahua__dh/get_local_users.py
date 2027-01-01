# ---------------------------------------------------------------------
# Dahua.DH.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import DahuaDHProfile


class Script(BaseGetLocalUsers[DahuaDHProfile]):
    name = "Dahua.DH.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        r = {}
        users_info = self.http.get("/cgi-bin/userManager.cgi?action=getUserInfoAll")
        for line, value in self.profile.parse_tokens(users_info):
            line_id = line[1]
            if line_id not in r:
                r[line_id] = {}
            if line[2] in {"Id", "Name", "Group"}:
                if line[2] == "Name":
                    r[line_id]["username"] = value
                elif line[2] == "Group":
                    r[line_id]["class"] = value
        return cast("list[GetLocalUsersItem]", list(r.values()))
