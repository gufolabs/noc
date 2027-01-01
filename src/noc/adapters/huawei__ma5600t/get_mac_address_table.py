# ---------------------------------------------------------------------
# Huawei.MA5600T.get_mac_address_table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import HuaweiMA5600TProfile


class Script(BaseGetMACAddressTable[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_mac_address_table"
    TIMEOUT = 240

    rx_line = re.compile(
        r"^\s*.*(?P<p_type>eth|adl|gpon)\s+(?P<mac>\S+)\s+"
        r"(?P<type>dynamic|static)\s+"
        r"(?P<interfaces>\d+\s*/\d+\s*/\d+)\s+"
        r"(?P<vpi>\d+|\-)\s+(?P<vci>\d+|\-)\s+"
        r"((?P<FLOWTYPE>\d+|\-)\s+(?P<FLOWPARA>\d+|\-)\s+)?(?P<vlan_id>\d+)\s*\n",
        re.MULTILINE,
    )

    def execute(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        r = []
        if not self.has_cli_display_mac:
            self.logger.warning("display mac-address is not supported")
            return cast("list[GetMACAddressTableItem]", r)
        ports = self.profile.fill_ports(self)
        adsl_port = "adsl"
        vdsl_port = "port"  # Need more examples
        gpon_port = "gpon"
        ethernet_port = "ethernet"
        for i in range(len(ports)):
            for p in ports[i]["s"]:
                if not ports[i]["s"][p]:
                    # Skip not running interface
                    continue
                if ports[i]["t"] == "ADSL":
                    try:
                        v = self.cli(f"display mac-address {adsl_port} 0/{int(i)}/{p}")
                    except self.CLISyntaxError:
                        v = self.cli(f"display mac-address port 0/{int(i)}/{p}")
                        adsl_port = "port"
                if ports[i]["t"] == "VDSL":
                    try:
                        v = self.cli(f"display mac-address {vdsl_port} 0/{int(i)}/{p}")
                    except self.CLISyntaxError:
                        v = self.cli(f"display mac-address port 0/{int(i)}/{p}")
                        vdsl_port = "port"
                if ports[i]["t"] == "GPON":
                    try:
                        v = self.cli(f"display mac-address {gpon_port} 0/{int(i)}/{p}")
                    except self.CLISyntaxError:
                        v = self.cli(f"display mac-address port 0/{int(i)}/{p}")
                        gpon_port = "port"
                if ports[i]["t"] in ["10GE", "GE", "FE", "GE-Optic", "GE-Elec", "FE-Elec"]:
                    try:
                        v = self.cli(f"display mac-address {ethernet_port} 0/{int(i)}/{p}")
                    except self.CLISyntaxError:
                        v = self.cli(f"display mac-address port 0/{int(i)}/{p}")
                        ethernet_port = "port"
                r.extend(
                    {
                        "vlan_id": match.group("vlan_id"),
                        "mac": match.group("mac"),
                        "interfaces": [f"0/{int(i)}/{p}"],
                        "type": {"dynamic": "D", "static": "S"}[match.group("type")],
                    }
                    for match in self.rx_line.finditer(v)
                )
        return cast("list[GetMACAddressTableItem]", r)
