# ---------------------------------------------------------------------
# Nateks.FlexGainACE16.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion
from noc.core.text import parse_kv

from .profile import NateksFlexGainACE16Profile


class Script(BaseGetVersion[NateksFlexGainACE16Profile]):
    name = "Nateks.FlexGainACE16.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.cli("show sysinfo", cached=True)
        pkv = parse_kv(
            {"1.hardware version": "hw", "2.software version": "sw", "3.serial number": "serial"}, v
        )

        return {
            "vendor": "Nateks",
            "platform": "ACE",
            "version": pkv["sw"],
            "attributes": {"HW version": pkv["hw"], "Serial Number": pkv["serial"]},
        }
