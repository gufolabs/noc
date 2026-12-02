# ---------------------------------------------------------------------
# AlliedTelesis.AT7500.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import AlliedTelesisAT8700Profile


class Script(BaseGetVersion[AlliedTelesisAT8700Profile]):
    name = "AlliedTelesis.AT8700.get_version"
    cache = True

    def execute(self) -> GetVersion:
        v = self.cli("show system")
        platform = ""
        version = ""

        for line in v.splitlines():
            line = line.split()
            if not line:
                continue
            if "Base" in line[0]:
                platform = line[2]
            if "Software" in line[0]:
                version = line[2].strip()

        return {"vendor": "Allied Telesis", "platform": platform, "version": version}
