# ---------------------------------------------------------------------
# Zyxel.DSLAM.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import ZyxelDSLAMProfile


class Script(BaseGetVersion[ZyxelDSLAMProfile]):
    name = "Zyxel.DSLAM.get_version"
    cache = True

    rx_ver = re.compile(
        r"^\s*Model: (\S+ / )?(?P<platform>\S+)\s*\n"
        r"^\s*ZyNOS version: (?P<version>\S+) \| \S+\s*\n"
        r".+?\n"
        r"^\s*Bootbase version: (?P<bootprom>\S+) \| \S+\s*\n"
        r".+?\n"
        r"^\s*Hardware version: (?P<hardware>\S+)\s*\n"
        r"^\s*Serial number: (?P<serial>\S+)\s*\n",
        re.MULTILINE | re.DOTALL,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        match = self.ensure_search(self.rx_ver, self.cli("sys info show"))
        return {
            "vendor": "ZyXEL",
            "platform": match.group("platform"),
            "version": match.group("version"),
            "attributes": {
                "Boot PROM": match.group("bootprom"),
                "HW version": match.group("hardware"),
                "Serial Number": match.group("serial"),
            },
        }
