# ---------------------------------------------------------------------
# Cisco.SCOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import CiscoSCOSProfile


class Script(BaseGetVersion[CiscoSCOSProfile]):
    name = "Cisco.SCOS.get_version"
    cache = True

    rx_version = re.compile(
        r"^System version: Version (?P<version>[^\n]+)", re.MULTILINE | re.DOTALL
    )
    rx_platform = re.compile(
        r"((Product ID\s+:\s+)|(Platform:\s+))(?P<platform>\S+)", re.MULTILINE | re.DOTALL
    )
    rx_prod_id = re.compile(r"Product S\/N\s+: (?P<prod_id>\S+)", re.MULTILINE | re.DOTALL)
    rx_chass_sn = re.compile(
        r"SCE8000 Chassis\n(.+\n)serial-num\s+:\s+(?P<chass_sn>\S+)", re.MULTILINE | re.DOTALL
    )

    def execute(self, **kwargs: Any) -> GetVersion:
        v = self.cli("show version", cached=True)
        match = self.rx_version.search(v)
        if match:
            version = match.group("version")
        match = self.rx_platform.search(v)
        if match:
            platform = match.group("platform")
        match = self.rx_prod_id.search(v)
        r = {"vendor": "Cisco", "platform": platform, "version": version, "attributes": {}}
        match = self.rx_prod_id.search(v)
        if match:
            r["attributes"].update({"product_id": match.group("prod_id")})
        match = self.rx_chass_sn.search(v)
        if match:
            r["attributes"].update({"chassis_sn": match.group("chass_sn")})
        return cast("GetVersion", r)
