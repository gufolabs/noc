# ---------------------------------------------------------------------
# AlliedTelesis.AT8000S.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import AlliedTelesisAT8000SProfile


class Script(BaseGetLocalUsers[AlliedTelesisAT8000SProfile]):
    name = "AlliedTelesis.AT8000S.get_local_users"
    rx_line = re.compile(r"^(?P<username>\S+)\s+(?P<privilege>1|15)$")

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("show users accounts")
        r = []
        for l in data.split("\n"):
            match = self.rx_line.match(l.strip())
            if match:
                r.append(
                    {
                        "username": match.group("username"),
                        "class": {"15": "superuser", "1": "operator"}[match.group("privilege")],
                        "is_active": True,
                    }
                )
        return cast("list[GetLocalUsersItem]", r)
