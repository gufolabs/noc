# ---------------------------------------------------------------------
# DLink.DGS3100.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import DLinkDGS3100Profile


class Script(BaseGetLocalUsers[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_local_users"
    rx_line = re.compile(
        r"^\s*(?P<username>\S+)\s+(?P<privilege>Admin|Operator|User|Power_User)\s*$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        return [
            {
                "username": match.group("username"),
                "class": {
                    "Admin": "superuser",
                    "Operator": "operator",
                    "User": "operator",
                    "Power_User": "operator",
                }[match.group("privilege")],
                "is_active": True,
            }
            for match in self.rx_line.finditer(self.cli("show account"))
        ]
