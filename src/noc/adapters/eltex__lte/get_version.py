# ---------------------------------------------------------------------
# Eltex.LTE.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexLTEProfile


class Script(BaseGetVersion[EltexLTEProfile]):
    name = "Eltex.LTE.get_version"
    cache = True

    rx_version = re.compile(r"^Eltex LTE software version\s+(?P<version>\S+\s+build\s+\d+)")
    rx_hw = re.compile(
        r"^Device type:\s+(?P<platform>\S+)\s*\n"
        r"(^Hardware revision:\s+(?P<hardware>\S+)\s*\n)?"
        r"^Serial number:\s+(?P<serial>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_version, v)
        version = match.group("version")
        r = {"vendor": "Eltex", "platform": "LTE", "version": version}
        with suppress(self.CLISyntaxError):
            v = self.cli("show factory settings", cached=True)
            match = self.ensure_search(self.rx_hw, v)
            r["platform"] = match.group("platform")
            r["attributes"] = {}
            r["attributes"]["Serial Number"] = match.group("serial")
            if match.group("hardware"):
                r["attributes"]["HW version"] = match.group("hardware")

        return cast("GetVersion", r)
