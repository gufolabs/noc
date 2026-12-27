# ---------------------------------------------------------------------
# Eltex.WOPLR.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import EltexWOPLRProfile


class Script(BaseGetVersion[EltexWOPLRProfile]):
    name = "Eltex.WOPLR.get_version"
    cache = True

    rx_platform = re.compile(r"^\s*hw-platform\s*(\||:)\s*(?P<platform>.+)", re.MULTILINE)
    rx_version = re.compile(r"^\s*software-version\s*(\||:)\s*(?P<version>\S+)", re.MULTILINE)
    rx_sn = re.compile(r"^\s*factory-serial-number\s*(\||:)\s*(?P<sn>\S+)", re.MULTILINE)
    rx_hwversion = re.compile(r"^\s*hw-revision\s*(\||:)\s*(?P<hwversion>\S+)", re.MULTILINE)

    def execute_cli(self, **kwargs) -> GetVersion:
        c = self.cli("monitoring information", cached=True)

        match = self.ensure_search(self.rx_platform, c)
        platform = match.group("platform")

        match = self.ensure_search(self.rx_version, c)
        version = match.group("version")

        match = self.ensure_search(self.rx_sn, c)
        sn = match.group("sn")

        match = self.ensure_search(self.rx_hwversion, c)
        hwversion = match.group("hwversion")
        return {
            "vendor": "Eltex",
            "platform": platform,
            "version": version,
            "attributes": {"HW version": hwversion, "Serial Number": sn},
        }
