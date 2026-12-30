# ---------------------------------------------------------------------
# Orion.NOS.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import OrionNOSProfile


class Script(BaseGetLocalUsers[OrionNOSProfile]):
    name = "Orion.NOS.get_local_users"

    rx_line = re.compile(r"^\s*(?P<username>\S+)\s+(?P<privilege>\d+)\s+Local\s*$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        r = []
        for match in self.rx_line.finditer(self.cli("show user")):
            if match.group("privilege") == "15":
                u_class = "superuser"
            else:
                u_class = "operator"
            r.append({"username": match.group("username"), "class": u_class, "is_active": True})
        return cast("list[GetLocalUsersItem]", r)
