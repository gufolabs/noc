# ---------------------------------------------------------------------
# Nateks.FlexGain.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import NateksFlexGainProfile


class Script(BaseGetVersion[NateksFlexGainProfile]):
    name = "Nateks.FlexGain.get_version"
    cache = True

    rx_ver = re.compile(
        r"Nateks\s*\n"
        r"System Description:(?P<platform>.+)\n"
        r"Hardware Version:(?P<hardware>\S+)\s*\n"
        r"Firmware Version:(?P<bootprom>\S+)\s*\n"
        r"Software Version:(?P<software>\S+)",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        match = self.ensure_search(self.rx_ver, self.cli("show version"))
        return {
            "vendor": "Nateks",
            "platform": match.group("platform").strip(),
            "version": match.group("software"),
            "attributes": {
                "Boot PROM": match.group("bootprom"),
                "HW version": match.group("hardware"),
            },
        }
