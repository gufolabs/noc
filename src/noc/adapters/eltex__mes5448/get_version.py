# ---------------------------------------------------------------------
# Eltex.MES5448.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexMES5448Profile


class Script(BaseGetVersion[EltexMES5448Profile]):
    name = "Eltex.MES5448.get_version"
    cache = True

    rx_version = re.compile(
        r"^Machine Model\.+ (?P<platform>\S+)\s*\n"
        r"^Serial Number\.+ (?P<serial>\S+)\s*\n"
        r"^Maintenance Level\.+ \S+\s*\n"
        r"^Manufacturer\.+ \S+\s*\n"
        r"^Burned In MAC Address\.+ (?P<mac>\S+)\s*\n"
        r"(^Boot version\.+ (?P<bootprom>\S+)\s*\n)?"
        r"^Software Version\.+ (?P<version>\S+).*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        ver = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_version, ver)
        r = {
            "vendor": "Eltex",
            "platform": match.group("platform"),
            "version": match.group("version").split("[")[0],
            "attributes": {"Serial Number": match.group("serial")},
        }
        if match.group("bootprom"):
            r["attributes"]["Boot PROM"] = match.group("bootprom")
        return cast("GetVersion", r)
