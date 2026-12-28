# ---------------------------------------------------------------------
# Extreme.Summit200.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ExtremeSummit200Profile


class Script(BaseGetVersion[ExtremeSummit200Profile]):
    name = "Extreme.Summit200.get_version"
    cache = True

    rx_version = re.compile(
        r"^System Serial Number\s*:\s*(?P<platform>\S+)\s+(?P<serial>.+?)\s\s+.+\n"
        r"^Image\s*:\s*Extremeware\s+Version (?P<version>\S+)\s.+\n"
        r"^\s*\n"
        r"^BootROM\s*:\s*(?P<bootprom>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version detail")
        match = self.ensure_search(self.rx_version, v)
        return {
            "vendor": "Extreme",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "Boot PROM": match.group("bootprom"),
                "Serial Number": match.group("serial"),
            },
        }
