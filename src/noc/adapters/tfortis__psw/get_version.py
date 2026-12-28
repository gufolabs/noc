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

from .profile import TFortisPSWProfile


class Script(BaseGetVersion[TFortisPSWProfile]):
    name = "TFortis.PSW.get_version"
    cache = True

    rx_html_ver = re.compile(
        r"Firmware version(?P<version>.*)Bootloader version(?P<bootloader>.*)\sMAC"
    )
    rx_html_platform = re.compile(r"^TFortis (?P<platform>.*)\x00")
    rx_html_platform2 = re.compile(r"(?P<platform>PSW-\S+)")

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.http.get("/header_name.shtml", eof_mark=b"</html>")
        v = strip_html_tags(v)
        platform = self.rx_html_platform.search(v)
        if not platform:
            platform = self.ensure_search(self.rx_html_platform2, v)
        v = self.http.get("/main.shtml", eof_mark=b"</html>")
        v = strip_html_tags(v)
        match = self.ensure_search(self.rx_html_ver, v)
        return {
            "vendor": "TFortis",
            "platform": platform.group("platform").strip("\x00"),
            "version": match.group("version"),
            "attributes": {"Bootloader": match.group("bootloader")},
        }
