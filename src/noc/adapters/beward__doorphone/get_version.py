# ---------------------------------------------------------------------
# Beward.Doorphone.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import BewardDoorphoneProfile


class Script(BaseGetVersion[BewardDoorphoneProfile]):
    name = "Beward.Doorphone.get_version"
    cache = True

    def normalize(self, responce: str) -> tuple:
        """
        Normalized params in responce:
        'Beward IP Doorphone DKS, 66030, DKS850430_rev5.3.2.2.2, 3.5.0.0.1.25.46'

        Args:
            responce:
        Returns:
            (platform, version, image) without spaces
        """
        a, _, b, c = responce.split(",")
        a = (" ").join(a.split(" ")[:3]) + b.split("_")[0]
        b = b.split("_")[1]
        return a.strip(), b.strip(), c.strip()

    def execute_snmp(self, **kwargs: Any) -> GetVersion | None:
        responce = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0])
        if responce:
            platform, version, image = self.normalize(responce)
            return {
                "vendor": "Beward",
                "platform": platform or "",
                "version": version or "",
                "image": image or "",
            }
