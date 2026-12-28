# ---------------------------------------------------------------------
# Hikvision.DSKV8.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any
from xml.etree import ElementTree as ET

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import HikvisionDSKV8Profile


class Script(BaseGetChassisID[HikvisionDSKV8Profile]):
    name = "Hikvision.DSKV8.get_chassis_id"
    cache = True

    def execute(self, **kwargs: Any):
        v = self.http.get("/ISAPI/System/deviceInfo", cached=True, use_basic=True)
        v = v.replace("\n", "")
        root = ET.fromstring(v)
        for child in root:
            key = child.tag.split("}")[1][0:]
            if key == "macAddress":
                mac = child.text
                break

        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
