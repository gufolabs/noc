# ---------------------------------------------------------------------
# Ericsson.SEOS.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import EricssonSEOSProfile


class Script(BaseGetInventory[EricssonSEOSProfile]):
    name = "Ericsson.SEOS.get_inventory"

    rx_trans = re.compile(
        r"Port\s*:\s*(\S+)\s*XFP\s*\S+\s*Media\s*"
        r"Type\s*:\s*([A-Za-z0-9 \/]+)\s*"
        r"Redback\s*Approved\s*:\s*(YES|NO)\s*"
        r"Diagnostic\s*Monitoring\s*:\s*\S+\s*"
        r"CLEI\s*code\s*:\s*\S*\s*"
        r"Serial\s*Number\s*:\s*(\S+)\s*\S+\s*:\s*(\S*)",
        re.DOTALL | re.IGNORECASE | re.MULTILINE,
    )

    def execute_cli(self, **kwargs: Any) -> list[GetInventory]:
        objects = []
        try:
            v = self.cli("show hardware")
            media = self.cli("show port trans")
        except self.CLISyntaxError as e:
            msg = "Not supported on"
            raise self.NotSupportedError(msg) from e
        for l in v.splitlines():
            if "backplane" in l:
                objects.append(
                    {
                        "builtin": False,
                        "description": "Chassis backplane",
                        "number": 0,
                        "part_no": "SE600",
                        "serial": l.split()[2].strip(),
                        "vendor": "Ericsson",
                        "type": "CHASSIS",
                    }
                )
            elif "fan tray" in l:
                objects.append(
                    {
                        "builtin": False,
                        "description": "Fan Tray",
                        "number": 1,
                        "part_no": "SE600-FAN",
                        "serial": l.split()[3].strip(),
                        "vendor": "Ericsson",
                        "type": "FAN",
                    }
                )
            elif "alarm card" in l:
                objects.append(
                    {
                        "builtin": False,
                        "description": "Alarm Card",
                        "number": 0,
                        "part_no": "SE600-ALARM",
                        "serial": l.split()[3].strip(),
                        "vendor": "Ericsson",
                        "type": "ALRM",
                    }
                )
            elif "-port" in l:
                objects.append(
                    {
                        "builtin": False,
                        "description": l.split()[1].strip(),
                        "number": l.split()[0].strip(),
                        "part_no": l.split()[1].strip(),
                        "serial": l.split()[2].strip(),
                        "vendor": "Ericsson",
                        "type": "CARD",
                    }
                )
                objects.extend(
                    {
                        "builtin": False,
                        "description": match[1].strip() + " " + match[4].strip(),
                        "number": match[0][2:],
                        "part_no": match[1].strip(),
                        "serial": match[3],
                        "vendor": "NoName",
                        "type": "XCVR",
                    }
                    for match in self.rx_trans.findall(media)
                    if l.split()[0].strip() == match[0].split("/")[0]
                )
            elif "xcrp" in l:
                objects.append(
                    {
                        "builtin": False,
                        "description": l.split()[1].strip(),
                        "number": l.split()[0].strip(),
                        "part_no": l.split()[1].strip(),
                        "serial": l.split()[2].strip(),
                        "vendor": "Ericsson",
                        "type": "MGMT",
                    }
                )
        return cast("list[GetInventory]", objects)
