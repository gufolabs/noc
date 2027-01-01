# ---------------------------------------------------------------------
# Ubiquiti.AirOS.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion
from noc.core.interface.parameter import (
    MACAddressParameter,
)
from noc.core.snmp.render import render_mac

from .profile import UbiquitiAirOSProfile


class Script(BaseGetVersion[UbiquitiAirOSProfile]):
    name = "Ubiquiti.AirOS.get_version"
    cache = True

    rx_version = re.compile(r"^(?P<prefix>\S+)\.\S+?\.(?P<version>(v\d+\.\d+.\d+))[\.\-]\S+$")

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        version = self.cli("cat /etc/version").strip()
        board = self.cli("grep board.name /etc/board.info").strip()
        board = board.split("=", 1)[1].strip()
        serial = self.cli("grep board.hwaddr /etc/board.info").strip()
        serial = serial.split("=", 1)[1].strip()
        return {
            "vendor": "Ubiquiti",
            "platform": board,
            "version": version,
            "attributes": {"Serial Number": serial},
        }

    def execute_snmp(self, **kwargs: Any) -> GetVersion:
        try:
            platform = self.snmp.getnext("1.2.840.10036.3.1.2.1.3", only_first=True)
            if platform:
                _, platform = platform[0]
            version = self.snmp.getnext("1.2.840.10036.3.1.2.1.4", only_first=True)
            version = version[0][1] if version else ""
            serial = self.snmp.getnext(
                "1.2.840.10036.2.1.1.1",
                only_first=True,
                display_hints={"1.2.840.10036.2.1.1.1": render_mac},
            )
            if serial:
                _, serial = serial[0]
        except TimeoutError as e:
            raise self.UnexpectedResultError from e

        v_match = self.ensure_search(self.rx_version, version)
        version = v_match.group("prefix") + "." + v_match.group("version")
        serial = MACAddressParameter().clean(serial).replace(":", "").upper()
        return cast(
            "GetVersion",
            {
                "vendor": "Ubiquiti",
                "platform": platform,
                "version": version,
                "attributes": {"Serial Number": serial},
            },
        )
