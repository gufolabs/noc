# ---------------------------------------------------------------------
# Sumavision.EMR.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import SumavisionEMRProfile


class Script(BaseGetVersion[SumavisionEMRProfile]):
    name = "Sumavision.EMR.get_version"

    rx_ver = re.compile(r"VID_WEB_VER = \"(?P<ver>.*?)\"", re.DOTALL | re.MULTILINE)

    def execute(self, **kwargs: Any) -> GetVersion:
        data = self.http.get("/en/version_info.asp", use_basic=True)
        match = self.rx_ver.search(data)
        if not match:
            raise self.UnexpectedResultError
        version = match.group("ver")
        return {
            "vendor": "Sumavision",
            "platform": "EMR",
            "version": version or "Unknown",
        }
