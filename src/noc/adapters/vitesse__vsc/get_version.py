# ---------------------------------------------------------------------
# Vitesse.VSC.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import VitesseVSCProfile


class Script(BaseGetVersion[VitesseVSCProfile]):
    name = "Vitesse.VSC.get_version"
    cache = True

    rx_platform = re.compile(r"^\s*Chipset ID\s+:\s+(?P<platform>\S+).*\n", re.MULTILINE)
    rx_board = re.compile(r"^\s*Board Type\s+:\s+(?P<platform>\S+)\n", re.MULTILINE)
    rx_version = re.compile(
        r"^\s*Software Version\s+: \S+ \(standalone\)( dev-build by)? (?P<version>.+)\n",
        re.MULTILINE,
    )
    rx_version2 = re.compile(
        r"^\s*Software Version\s+: (?P<version>.+)\n",
        re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match1 = self.rx_board.search(v)
        if not match1 or not match1.group("platform").startswith("NTS"):
            match1 = self.ensure_search(self.rx_platform, v)
        match2 = self.rx_version.search(v)
        if not match2:
            match2 = self.ensure_search(self.rx_version2, v)
        return {
            "vendor": "Vitesse",
            "platform": match1.group("platform"),
            "version": match2.group("version"),
        }
