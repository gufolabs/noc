# ----------------------------------------------------------------------
# Cisco.SMB.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import CiscoSMBProfile


class Script(BaseGetVersion[CiscoSMBProfile]):
    name = "Cisco.SMB.get_version"
    cache = True

    rx_ver = re.compile(
        r"^SW version\s+(?P<version>[^\s,]+).+"
        r"Boot version\s+(?P<bootver>[^\s,]+).+"
        r"HW version\s+(?P<hwver>[^\s]+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_ver2 = re.compile(
        r"^Active-image: flash://system/images/(?P<image>\S+bin)\s*\n"
        r"^\s+Version: (?P<version>\S+)",
        re.MULTILINE,
    )
    rx_platform = re.compile(r"System Description:\s+(?P<platform>.+)\n", re.IGNORECASE)
    rx_inventory = re.compile(
        r"^PID:\s*(?P<pid>\S+)\s+VID:\s*\S+\s+SN:\s*(?P<sn>\S+)\s*$", re.MULTILINE
    )

    def execute_cli(self) -> GetVersion:
        s = self.cli("show system", cached=True)
        pmatch = self.ensure_search(self.rx_platform, s)
        v = self.cli("show version", cached=True)
        vmatch = self.rx_ver.search(v)
        if not vmatch:
            vmatch = self.ensure_search(self.rx_ver2, v)
            if vmatch:
                return {
                    "vendor": "Cisco",
                    "platform": pmatch.group("platform"),
                    "version": vmatch.group("version"),
                    "attributes": {"image": vmatch.group("image")},
                }
        try:
            i = self.cli("show inventory", cached=True)
            imatch = self.ensure_search(self.rx_inventory, i)
            pid = imatch.group("pid")
            sn = imatch.group("sn")
        except self.CLISyntaxError:
            pid = None
            sn = None
        return {
            "vendor": "Cisco",
            "platform": pmatch.group("platform"),
            "version": vmatch.group("version"),
            "attributes": {
                "Boot PROM": vmatch.group("bootver"),
                "HW version": vmatch.group("hwver"),
                "Serial Number": sn,
                "pid": pid,
            },
        }
