# ---------------------------------------------------------------------
# Rotek.RTBS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import RotekRTBSProfile


class Script(BaseGetVersion[RotekRTBSProfile]):
    name = "Rotek.RTBS.get_version"
    cache = True
    reuse_cli_session = False
    keep_cli_session = False

    def execute(self, **kwargs: Any) -> GetVersion:
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                oid = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
                platform = oid.split(",")[0].strip()
                version = oid.split(",")[1].strip()
                return {
                    "vendor": "Rotek",
                    "version": version,
                    "platform": platform,
                    # "attributes": {
                    # "HW version": hwversion}
                }

        # Fallback to CLI
        try:
            c = self.cli("show software version")
        except self.CLISyntaxError:
            c = self.cli("show software-version")
        line = c.split(":")
        res = line[1].strip().split(".", 2)
        hwversion = f"{res[0]}.{res[1]}"
        version = res[2].strip()
        result = {"vendor": "Rotek", "version": version, "attributes": {"HW version": hwversion}}
        with self.profile.shell(self):
            v = self.cli("cat /etc/product", cached=True)
            for line in v.splitlines():
                li = line.split(" = ", 1)
                if "product.id" in li[0]:
                    platform = li[1].strip()
                    result["platform"] = platform
        return cast("GetVersion", result)
