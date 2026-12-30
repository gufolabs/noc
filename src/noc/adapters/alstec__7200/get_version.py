# ---------------------------------------------------------------------
# Alstec.7200.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import Alstec7200Profile


class Script(BaseGetVersion[Alstec7200Profile]):
    name = "Alstec.7200.get_version"
    cache = True

    rx_ver = re.compile(
        r"^Machine Type\.+ (?:ALS24|VDSL2-24).+\n"
        r"^\s+(?:\S+\s+)?GE/Stack\s*\n"
        r"^Burned In MAC Address\.+ (?P<mac>\S+)\s*\n"
        r"^Software Version\.+ (?P<version>\S+)\s*\n"
        r"(^Bootloader Version\.+ (?P<bootprom>\S+)\s*\n)?",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        r = {"vendor": "Alstec", "platform": "7200", "version": match.group("version")}
        if match.group("bootprom"):
            r["attributes"] = {}
            r["attributes"]["Boot PROM"] = match.group("bootprom")

        return cast("GetVersion", r)
