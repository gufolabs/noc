# ---------------------------------------------------------------------
# Eltex.MES.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import EltexMESProfile


class Script(BaseGetLocalUsers[EltexMESProfile]):
    name = "Eltex.MES.get_local_users"

    rx_name = re.compile(
        r"^username\s+(?P<username>\S+)\s+password encrypted "
        r"(\S+\s+privilege\s+(?P<privilege>\d+)|.*)"
    )
    rx_priv = re.compile(r"^(\S+\s|\s+\S+\s|\S+\s+\S+\s)+(?P<privilege>\d+)")

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        data = self.scripts.get_config()
        r = []
        data = data.split("\n")
        for i in range(len(data)):
            name = self.rx_name.search(data[i].strip())
            if name:
                user_class = "operator"
                if name.group("privilege"):
                    privilege = name.group("privilege")
                else:
                    i = i + 1
                    priv = self.ensure_match(self.rx_priv, data[i].strip())
                    privilege = priv.group("privilege")
                if privilege == "15":
                    user_class = "superuser"
                else:
                    user_class = privilege
                r.append(
                    {"username": name.group("username"), "class": user_class, "is_active": True}
                )
        return cast("list[GetLocalUsersItem]", r)
