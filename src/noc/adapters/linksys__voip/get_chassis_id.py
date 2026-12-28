# ---------------------------------------------------------------------
# Linksys.VoIP.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.text import strip_html_tags

from .profile import LinksysVoIPProfile


class Script(BaseGetChassisID[LinksysVoIPProfile]):
    name = "Linksys.VoIP.get_chassis_id"
    cache = True

    rx_mac = re.compile(r"^MAC Address:(?P<mac>\S+)Client Certificate:", re.MULTILINE)

    def execute(self, **kwargs: Any):
        mac = self.http.get("/")
        mac = strip_html_tags(mac)
        mac = self.ensure_search(self.rx_mac, mac)
        mac = mac.group("mac")
        return {"first_chassis_mac": mac, "last_chassis_mac": mac}
