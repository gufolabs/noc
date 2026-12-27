# ---------------------------------------------------------------------
# Symbol.AP.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import SymbolAPProfile


class Script(BaseGetVersion[SymbolAPProfile]):
    name = "Symbol.AP.get_version"
    cache = True

    rx_ver = re.compile(
        r"^(?P<platform>AP\S+) version (?P<version>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_serial = re.compile(r"^System serial number is (?P<serial>\S+)\s*\n", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, v)
        match1 = self.ensure_search(self.rx_serial, v)
        return {
            "vendor": "Symbol",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "Serial Number": match1.group("serial"),
            },
        }
