# ---------------------------------------------------------------------
# Telecom.CPE.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import TelecomCPEProfile


class Script(BaseGetVersion[TelecomCPEProfile]):
    name = "Telecom.CPE.get_version"
    cache = True
    rx_bt_param = re.compile(
        r"^.* model: NPOTELECOM (?P<platform>.+) kernel: (?P<kernel>.+) software: (?P<version>.*) machine:.*",
        re.IGNORECASE,
    )

    def normalize_param(self, oid: str) -> tuple[str, str | None, dict | None]:
        """
        Normalize platform name from OID String

        "sysname: Linux model: NPOTELECOM CPE-WIFI-2G kernel: 5.4.238 software: OpenWrt 21.02.7 r16847-f8282da11e machine: mips manufacturer: NPOTELECOM"
        platform: NPOTELECOM CPE-WIFI-2G
        version: OpenWrt 21.02.7 r16847-f8282da11e
        attributes:
            kernel: 5.4.238
        Returns:
            platform, version, attributes
        """
        platform, version, attributes = None, None, {}
        match = self.rx_bt_param.match(oid)
        if match:
            platform, kernel, version = match.groups()
            if kernel:
                attributes["kernel"] = kernel
        return platform, version, attributes

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        oid = self.snmp.get("1.3.6.1.2.1.1.1.0")
        platform, version, attributes = self.normalize_param(oid)
        return cast(
            "GetVersion",
            {
                "vendor": "Telecom",
                "version": version or "",
                "platform": platform or "",
                "attributes": attributes or "",
            },
        )
