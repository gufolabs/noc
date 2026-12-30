# ---------------------------------------------------------------------
# Cisco.ASA.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory, GetInventory

from .profile import CiscoASAProfile


class Script(BaseGetInventory[CiscoASAProfile]):
    name = "Cisco.ASA.get_inventory"

    rx_item = re.compile(
        r"^Name:\s*\"(?P<name>[^\"]+)\", DESCR:\s*\"(?P<descr>[^\"]+)\"\n"
        r"PID:\s*(?P<pid>\S+)?\s*,\s*VID:\s*(?P<vid>\S+)?\s*,\s*SN:\s*(?P<serial>\S+)",
        re.MULTILINE | re.DOTALL,
    )
    rx_trans = re.compile(r"((?:100|1000|10G)BASE\S+)")

    def execute(self, **kwargs: Any) -> list[GetInventory]:
        objects = []
        if self.capabilities.get("Cisco | ASA | Security | Context | Mode"):
            if self.capabilities["Cisco | ASA | Security | Context | Mode"] == "multiple":
                self.cli("changeto system")
        v = self.cli("show inventory")
        for match in self.rx_item.finditer(v):
            type, number, part_no = self.get_type(
                match.group("name"), match.group("pid"), match.group("descr"), len(objects)
            )
            if not part_no:
                continue
            vendor = "CISCO" if "NoName" not in part_no else "NONAME"
            objects.append(
                {
                    "type": type,
                    "number": number,
                    "vendor": vendor,
                    "serial": match.group("serial"),
                    "description": match.group("descr"),
                    "part_no": [part_no],
                    "revision": match.group("vid"),
                    "builtin": False,
                }
            )
        return cast("list[GetInventory]", objects)

    def get_type(self, name, pid, descr, lo) -> tuple[str | None, str | None, str | None]:
        """
        Get type, number and part_no
        """
        if (
            "Transceiver" in descr
            or name.startswith("GigabitEthernet")
            or name.startswith("TenGigabitEthernet")
            or pid.startswith("X2-")
        ):
            # Transceivers
            # Get number
            if name.startswith("Transceiver "):
                # Get port number
                _, number = name.rsplit("/", 1)
            elif name.startswith("GigabitEthernet"):
                number = name.split(" ", 1)[0].split("/")[-1]
            elif name.startswith("TenGigabitEthernet"):
                if " " in name:
                    number = name.split(" ", 1)[0].split("/")[-1]
                else:
                    number = name.split("/")[-1]
            else:
                number = None
            if pid in ("N/A", "Unspecified") or self.rx_trans.search(pid):
                # Non-Cisco transceivers
                pid = self.get_transceiver_pid(descr)
                if not pid:
                    return None, None, None
                return "XCVR", number, pid
            return "XCVR", number, pid
        if name.lower() == "chassis":
            return "CHASSIS", None, pid
        if "-PWR-" in pid:
            # Power supply
            if name.lower() == "power supply":
                number = "0"
            else:
                number = name.split()[1]
            return "PSU", number, pid
        # Unknown
        return None, None, None

    def get_transceiver_pid(self, descr) -> str | None:
        match = self.rx_trans.search(descr.upper().replace("-", ""))
        if match:
            return f"Unknown | Transceiver | {match.group(1).upper()}"
        return None
