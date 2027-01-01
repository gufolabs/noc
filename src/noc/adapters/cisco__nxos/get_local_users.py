# ---------------------------------------------------------------------
# Cisco.NXOS.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import CiscoNXOSProfile


class Script(BaseGetLocalUsers[CiscoNXOSProfile]):
    name = "Cisco.NXOS.get_local_users"

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.cli("show user-account | no-more")
        r = []
        cu = {}
        for line in data.split("\n"):
            line = line.strip()
            if line.startswith("user:"):
                if cu:
                    r.append(cu)
                cu = {"username": line[5:], "is_active": True}
            elif cu and line.startswith("roles:"):
                for role in line[6:].split(" "):
                    if role == "network-operator":
                        role = "operator"
                    elif role == "network-admin":
                        role = "superuser"
                    if "class" not in cu:
                        cu["class"] = role
                    elif cu["class"] == "superuser":
                        continue
                    else:
                        cu["class"] = role
        if cu:
            r.append(cu)
        return cast("list[GetLocalUsersItem]", r)
