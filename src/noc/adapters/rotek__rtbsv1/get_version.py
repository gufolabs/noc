# ---------------------------------------------------------------------
# Rotek.RTBSv1.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.mib import mib

from .profile import RotekRTBSv1Profile


class Script(BaseGetVersion[RotekRTBSv1Profile]):
    name = "Rotek.RTBSv1.get_version"
    cache = True
    reuse_cli_session = False
    keep_cli_session = False
    always_prefer = "S"

    def execute_snmp(self, **kwargs) -> GetVersion:
        oid = self.snmp.get(mib["SNMPv2-MIB::sysDescr", 0], cached=True)
        platform = f"{oid.split(' ')[0].strip()}.{oid.split(' ')[1].strip()}"
        version = oid.split(" ")[2].strip()

        return {
            "vendor": "Rotek",
            "version": version,
            "platform": platform,
            # "attributes": {
            # "HW version": hwversion}
        }

    def execute_cli(self, **kwargs) -> GetVersion:
        try:
            c = self.cli("show software version")
        except self.CLISyntaxError:
            c = self.cli("show software-version")
        line = c.split(":")
        res = line[1].strip().split(".", 2)
        hwversion = f"{res[0]}.{res[1]}"
        sw = res[2].strip()
        result = {"vendor": "Rotek", "version": sw, "attributes": {"HW version": hwversion}}
        with self.profile.shell(self):
            v = self.cli("cat /etc/product", cached=True)
            for line in v.splitlines():
                li = line.split(":", 1)
                if "productName" in li[0]:
                    platform = li[1].strip().replace(" ", ".").replace('"', "").replace(",", "")
                    result["platform"] = platform
        return cast("GetVersion", result)
