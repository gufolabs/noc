# ----------------------------------------------------------------------
# Alcatel.7302.get_version
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from contextlib import suppress
from typing import cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import Alcatel7302Profile


class Script(BaseGetVersion[Alcatel7302Profile]):
    name = "Alcatel.7302.get_version"
    cache = True

    rx_sys = re.compile(r"actual-type\s*?:\s*(?P<platform>.+?)\s*$", re.MULTILINE)
    rx_slots = re.compile(r"slot count\s*:\s*(?P<slot_count>\d+)")
    rx_shelf = re.compile(r"^\s*1/1\s+(?P<platform>\S+)\s+yes", re.MULTILINE)
    rx_ver = re.compile(r".+?\/*(?P<version>[A-Za-z0-9.]+?)\s+\S+\s+active", re.MULTILINE)

    port_map = {
        7: "7330",
        10: "7330",
        11: "7330",
        14: "7330",
        18: "7302",
        19: "7302",
        21: "7302",
    }  # show equipment slot for 7302 with one control plate return 19 slots

    def execute_cli(self, **kwargs) -> GetVersion:
        self.cli("environment inhibit-alarms mode batch", ignore_errors=True)
        try:
            v = self.cli("show equipment slot", cached=True)
        except self.CLIOperationError as e:
            msg = "Internal processing error"
            raise NotImplementedError(msg) from e
        slots = self.ensure_search(self.rx_slots, v)
        platform = self.port_map[int(slots.group("slot_count"))]
        try:
            v = self.cli("show software-mngt oswp")
            version = self.ensure_search(self.rx_ver, v).group("version")
        except self.CLISyntaxError:
            version = "Unknown"
        try:
            v = self.cli("show equipment isam")
            match = self.rx_sys.search(v)
            if match:
                if match.group("platform") in ["leeu", "leus"]:
                    platform = platform + "XD"
                elif match.group("platform") == "lneu":
                    platform = platform + "FD"
        except self.CLISyntaxError:
            try:
                v = self.cli("show equipment gebc")
                match = self.rx_sys.search(v)
                if match:
                    if match.group("platform") == "mlsa":
                        platform = platform + "FD"
            except self.CLISyntaxError:
                with suppress(self.CLISyntaxError):
                    v = self.cli("show equipment shelf")
                    match = self.shelf.search(v)
                    if match:
                        if match.group("platform") == "mlts-g":
                            platform = platform + "FD"

        return {
            "vendor": "Alcatel",
            "platform": platform,
            "version": version,
        }

    rack_map = {
        "ARAM-D": "7330",  # Mini shelf 7330 FTTN host (4LT-slots)
        "ALTS-T": "7302",  # ETSI shelf for lineboard
        "ASPS-A": "",  # ETSI splitter shelf with backplane
        "ASPS-C": "",  # ETSI splitter shelf without backplane
        "EREM-A": "7330",  # 7330 FTTN Remote expansion Module, REM-XD
        "OLTS-M": "7342",
        # "NFXS-A": "",
        "NFXS-B": "7330",
    }

    def execute_snmp(self, **kwargs) -> GetVersion:
        v = self.snmp.get("1.3.6.1.4.1.637.61.1.23.2.1.4.17")
        platform = self.rack_map.get(v, "7302")
        v = self.snmp.get("1.3.6.1.4.1.637.61.1.23.2.1.3.1")
        if v in ["LEEU", "LEUS", "MLSA"]:
            platform = platform + "XD"
        elif v == "LNEU":
            platform = platform + "FD"
        version = None
        for oid, v in self.snmp.getnext("1.3.6.1.4.1.637.61.1.24.1.1.1.2"):
            if v == "NO_OSWP":
                continue
            version = v.split("/")[-1]
            break

        return cast(
            "GetVersion",
            {
                "vendor": "Alcatel",
                "platform": platform,
                "version": version,
            },
        )
