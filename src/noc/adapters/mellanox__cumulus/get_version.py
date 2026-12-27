# ---------------------------------------------------------------------
# Mellanox.Cumulus.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.text import parse_table

from .profile import MellanoxCumulusProfile


class Script(BaseGetVersion[MellanoxCumulusProfile]):
    name = "Mellanox.Cumulus.get_version"
    cache = True

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("decode-syseeprom", cached=True)
        for i in parse_table(v, max_width=250):
            if i[0] == "Part Number":
                platform = i[3]
            elif i[0] == "Serial Number":
                serial = i[3]
            elif i[0] == "Device Version":
                hardware = i[3]
            elif i[0] == "ONIE Version":
                version = i[3]
        return {
            "vendor": "Mellanox",
            "platform": platform,
            "version": version,
            "attributes": {
                "HW version": hardware,
                "Serial Number": serial,
            },
        }
