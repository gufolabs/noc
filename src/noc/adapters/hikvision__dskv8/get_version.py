# ---------------------------------------------------------------------
# Hikvision.DSKV8.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast
from xml.etree import ElementTree as ET

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HikvisionDSKV8Profile


class Script(BaseGetVersion[HikvisionDSKV8Profile]):
    name = "Hikvision.DSKV8.get_version"
    cache = True

    rx_date = re.compile(r"(?P<yy>\d\d)(?P<mm>\d\d)(?P<dd>\d\d)")

    def execute(self, **kwargs: Any) -> GetVersion:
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

        def _text(tag: str) -> str | None:
            el = root.find(tag, ns)
            return el.text if el is not None else None

        return cast(
            "GetVersion",
            {
                "vendor": "Hikvision",
                "platform": _text("isapi:model"),
                "version": _text("isapi:firmwareVersion"),
                "attributes": {
                    # "Boot PROM": match.group("bootprom"),
                    "Build Date": _text("isapi:firmwareReleasedDate"),
                    "HW version": _text("isapi:firmwareVersion"),
                    "Serial Number": _text("isapi:serialNumber"),
                    # "Firmware Type":
                },
            },
        )
