# ---------------------------------------------------------------------
# Iskratel.MBAN.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import IskratelMBANProfile


class Script(BaseGetVersion[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_version"
    cache = True

    rx_ver = re.compile(
        r"^\s*CPU: IskraTEL (?P<platform>\S+) .+\n"
        r"^\s*VxWorks: \S+\s*\n"
        r"^\s*Kernel: WIND version \S+\s*\n"
        r"^\s(ADSL(?:2PLUS)? over (?:POTS|ISDN) GS|SHDSL) firmware version:\s+(?P<version>\S+)\s*\n",
        re.MULTILINE,
    )
    rx_steer_ver = re.compile(r"IL\s*steer\s*:\s*(?P<version>\S+)")
    rx_inv1 = re.compile(
        r"^\s*(?P<number>\d+)\s+\S+\s+\S+\s+(?P<part_no>U\S+)\s+(?P<serial>[NZ]\S+)\s+",
        re.MULTILINE,
    )
    rx_inv2 = re.compile(
        r"^\s*(?P<number>\d+)\s+\S+\s+(?P<part_no>U\S+)\s+[UN]\S+\s+(?P<serial>[0-9A-Z\/]+)\s+",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        c = self.cli("show version", cached=True)
        match = self.ensure_search(self.rx_ver, c)
        version = match.group("version")
        if self.rx_steer_ver.search(c):
            version = self.ensure_search(self.rx_steer_ver, c).group("version")
        r = {
            "vendor": "Iskratel",
            "platform": match.group("platform"),
            "version": version,
        }
        c = self.cli("show board", cached=True)
        match = self.rx_inv1.search(c)
        if not match:
            match = self.ensure_search(self.rx_inv2, c)
        if match.group("serial") != "N/A":
            r["attributes"] = {}
            r["attributes"]["Serial Number"] = match.group("serial")
        return cast("GetVersion", r)
