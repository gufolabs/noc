# ---------------------------------------------------------------------
# Huawei.VRP3.get_version
# sergey.sadovnikov@gmail.com
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HuaweiVRP3Profile


class Script(BaseGetVersion[HuaweiVRP3Profile]):
    name = "Huawei.VRP3.get_version"

    cache = True
    rx_ver = re.compile(r"\S+\s+(?P<version>\S+)\((?P<platform>\S+)\) Version , RELEASE SOFTWARE")
    rx_5103_old = re.compile(r"\s+MA5100(?P<version>\S+)\sRELEASE SOFTWARE")
    rx_bios = re.compile(r"\s+BIOS Version is\s+(?P<bios>\S+)")

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version")
        try:
            match = self.ensure_search(self.rx_ver, v)
            platform = match.group("platform")
            version = match.group("version")
        except self.UnexpectedResultError:
            match = self.ensure_search(self.rx_5103_old, v)
            version = match.group("version")
            platform = "MA5103"
        r: dict[str, Any] = {
            "vendor": "Huawei",
            "platform": platform,
            "version": version,
        }
        bios = self.rx_bios.search(v)
        if bios:
            r.update({"attributes": {}})
            r["attributes"].update({"Boot PROM": bios.group("bios")})
        return cast("GetVersion", r)
