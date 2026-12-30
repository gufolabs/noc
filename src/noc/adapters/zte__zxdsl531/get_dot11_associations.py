# ---------------------------------------------------------------------
# ZTE.ZXDSL531.get_dot11_associations
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_dot11_associations import (
    BaseGetDot11Associations,
    GetDot11AssociationsItem,
)
from noc.core.text import strip_html_tags

from .profile import ZTEZXDSL531Profile

rx_mac = re.compile(
    "(?P<mac>[0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2})"
)


class Script(BaseGetDot11Associations[ZTEZXDSL531Profile]):
    name = "ZTE.ZXDSL531.get_dot11_associations"

    def execute(self, **kwargs: Any) -> list[GetDot11AssociationsItem]:
        if self.access_profile.scheme == self.TELNET:
            v = self.cli("wlctl authe_sta_list")
        elif self.access_profile.scheme == self.HTTP:
            v = self.http.get("/wlclientview.cmd")
            v = strip_html_tags(v)
        else:
            msg = "Unsupported access scheme"
            raise Exception(msg)
        r = []
        for l in v.split("\n"):
            m = rx_mac.search(l)
            if m:
                r.append({"mac": m.group("mac")})
        return cast("list[GetDot11AssociationsItem]", r)
