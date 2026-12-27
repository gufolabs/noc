# ---------------------------------------------------------------------
# ZTE.ZXDSL531.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import ensure_search, strip_html_tags

from .profile import ZTEZXDSL531Profile

rx_html_ver = re.compile(r"Firmware Version\s+\S+\s+(?P<version>\S+)")


class Script(BaseGetVersion[ZTEZXDSL531Profile]):
    name = "ZTE.ZXDSL531.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        if self.access_profile.scheme == self.TELNET:
            v = self.cli("swversion show")
            _platform, version = v.split()
        elif self.access_profile.scheme == self.HTTP:
            v = self.http.get("/info.html")
            v = strip_html_tags(v)
            match = ensure_search(rx_html_ver, v)
            version = match.group("version")
        else:
            msg = "Unsupported access scheme"
            raise Exception(msg)
        return {"vendor": "ZTE", "platform": "ZXDSL531", "version": version}
