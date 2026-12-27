# ---------------------------------------------------------------------
# Linksys.VoIP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import strip_html_tags

from .profile import LinksysVoIPProfile


class Script(BaseGetVersion[LinksysVoIPProfile]):
    name = "Linksys.VoIP.get_version"
    cache = True

    rx_platform = re.compile(
        r"^Product Name:(?P<platform>\S+)Serial Number:(?P<serial>\S+)$", re.MULTILINE
    )
    rx_version = re.compile(
        r"^Software Version:(?P<version>\S+)Hardware Version:(?P<hardware>\S+)$",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.http.get("/")
        v = strip_html_tags(v)
        platform = self.ensure_search(self.rx_platform, v)
        version = self.ensure_search(self.rx_version, v)
        return {
            "vendor": "Linksys",
            "platform": platform.group("platform"),
            "version": version.group("version"),
            "attributes": {
                "HW version": version.group("hardware"),
                "Serial Number": platform.group("serial"),
            },
        }
