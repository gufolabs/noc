# ---------------------------------------------------------------------
# Alentis.NetPing.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import AlentisNetPingProfile


class Script(BaseGetLocalUsers[AlentisNetPingProfile]):
    name = "Alentis.NetPing.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.profile.var_data(self, "/setup_get.cgi")
        return [{"username": data["uname"], "class": "superuser", "is_active": True}]
