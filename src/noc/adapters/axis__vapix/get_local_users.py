# ---------------------------------------------------------------------
# Axis.VAPIX.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import AxisVAPIXProfile


class Script(BaseGetLocalUsers[AxisVAPIXProfile]):
    name = "Axis.VAPIX.get_local_users"

    axpairs = {"axadmin": "superuser", "axoper": "operator", "axview": "view"}

    def adduser(self, section, userclass) -> None:
        users = self.axconfig.get(section, "").split(",")
        for user in users:
            if user not in self.userlist:
                self.userlist.append(user)
                self.r.append(
                    GetLocalUsersItem(username=user, **{"class": userclass, "is_active": True})
                )

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        self.r: list[GetLocalUsersItem] = []
        self.userlist = []

        self.axconfig = self.profile.get_dict(
            self, command="/pwdgrp.cgi?action=get", eof_mark=b"logout"
        )

        for section, userclass in self.axpairs.items():
            self.adduser(section, userclass)

        return self.r
