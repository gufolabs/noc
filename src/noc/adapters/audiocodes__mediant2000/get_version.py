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

from .profile import AudiocodesMediant2000Profile


class Script(BaseGetVersion[AudiocodesMediant2000Profile]):
    name = "Audiocodes.Mediant2000.get_version"
    cache = True

    rx_ver = re.compile(
        r"^Board type: (?P<platform>.+), firmware version (?P<version>\S+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_html_ver = re.compile(r"Version ID:\s+(?P<version>\S+)", re.MULTILINE | re.DOTALL)

    def execute(self, **kwargs: Any) -> GetVersion:
        if "http_protocol" in self.credentials:
            return self.execute_http()
        return self.execute_cli()

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show info")
        match = self.ensure_search(self.rx_ver, v)
        return {
            "vendor": "Audiocodes",
            "platform": match.group("platform"),
            "version": match.group("version"),
        }

    def execute_http(self) -> GetVersion:
        v = self.http.get("/SoftwareVersion")
        v = strip_html_tags(v)
        match = self.ensure_search(self.rx_html_ver, v)
        return {
            "vendor": "Audiocodes",
            "platform": "Mediant2000",
            "version": match.group("version"),
        }
