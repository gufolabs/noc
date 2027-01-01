# ---------------------------------------------------------------------
# Hikvision.DSKV8.get_local_users
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from copy import copy
from typing import Any, cast
from xml.etree import ElementTree as ET

# NOC modules
from noc.core.adapters.get_local_users import BaseGetLocalUsers, GetLocalUsersItem

from .profile import HikvisionDSKV8Profile


class Script(BaseGetLocalUsers[HikvisionDSKV8Profile]):
    name = "Hikvision.DSKV8.get_local_users"

    def xml_2_dict(self, r, root: bool = True):
        if root:
            t = r.tag.split("}")[1][0:]
            return {t: self.xml_2_dict(r, False)}
        d = copy(r.attrib)
        if r.text:
            d["_text"] = r.text
        for x in r.findall("./*"):
            t = x.tag.split("}")[1][0:]
            if t not in d:
                d[t] = []
            d[t].append(self.xml_2_dict(x, False))
        return d

    def execute(self, **kwargs: Any) -> list[GetLocalUsersItem]:
        r = []
        v = self.http.get("/ISAPI/Security/users", json=False, cached=True, use_basic=True)
        root = ET.fromstring(v)
        v = self.xml_2_dict(root)
        users = v["UserList"]["User"]

        r.extend(
            {
                "username": i["userName"][0]["_text"],
                "class": {
                    "Administrator": "superuser",
                    "Viewer": "operator",
                    "Operator": "operator",
                }[i["userLevel"][0]["_text"]],
                "is_active": True,
            }
            for i in users
        )
        return cast("list[GetLocalUsersItem]", r)
