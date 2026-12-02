# ---------------------------------------------------------------------
# Hikvision.DSKV8.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from xml.etree import ElementTree as ET

# NOC modules
from noc.core.adapters.igetversion import BaseGetVersion, GetVersion

from .profile import HikvisionDSKV8Profile


class Script(BaseGetVersion[HikvisionDSKV8Profile]):
    name = "Hikvision.DSKV8.get_version"
    cache = True

    rx_date = re.compile(r"(?P<yy>\d\d)(?P<mm>\d\d)(?P<dd>\d\d)")

    def execute(self) -> GetVersion:
        ns = {
            "isapi": "http://www.isapi.org/ver20/XMLSchema",
            "std-cgi": "http://www.std-cgi.com/ver20/XMLSchema",
            "hikvision": "http://www.hikvision.com/ver20/XMLSchema",
        }
        v = self.http.get("/ISAPI/System/deviceInfo", cached=True, use_basic=True)
        v = v.replace("\n", "")
        if "std-cgi" in v:
            ns["ns"] = ns["std-cgi"]
        elif "www.hikvision.com" in v:
            ns["ns"] = ns["hikvision"]
        else:
            ns["ns"] = ns["isapi"]
        root = ET.fromstring(v)

        return {
            "vendor": "Hikvision",
            "platform": root.find("isapi:model", ns).text,
            "version": root.find("isapi:firmwareVersion", ns).text,
            "attributes": {
                # "Boot PROM": match.group("bootprom"),
                "Build Date": root.find("isapi:firmwareReleasedDate", ns).text,
                "HW version": root.find("isapi:firmwareVersion", ns).text,
                "Serial Number": root.find("isapi:serialNumber", ns).text,
                # "Firmware Type":
            },
        }
