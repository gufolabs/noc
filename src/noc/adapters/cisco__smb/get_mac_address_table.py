# ----------------------------------------------------------------------
# Cisco.SMB.get_mac_address_table
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_mac_address_table import BaseGetMACAddressTable, GetMACAddressTableItem

from .profile import CiscoSMBProfile


class Script(BaseGetMACAddressTable[CiscoSMBProfile]):
    name = "Cisco.SMB.get_mac_address_table"
    rx_line = re.compile(
        r"^\s*(?P<vlan_id>\d{1,4})\s+(?P<mac>\S+)\s+(?P<interfaces>\S+)\s+(?P<type>\S+)\s*$"
    )
    ignored_interfaces = "0"

    def is_ignored_interface(self, i):
        return i.lower() in self.ignored_interfaces

    def execute_cli(
        self, interface=None, vlan=None, mac=None, **kwargs: Any
    ) -> list[GetMACAddressTableItem]:
        cmd = "show mac address-table"
        if mac is not None:
            cmd += f" address {self.profile.convert_mac(mac)}"
        if interface is not None:
            cmd += f" interface {interface}"
        if vlan is not None:
            cmd += f" vlan {vlan}"
        try:
            macs = self.cli(cmd)
        except self.CLISyntaxError:
            cmd = cmd.replace("mac address-table", "mac-address-table")
            try:
                macs = self.cli(cmd)
            except self.CLISyntaxError as e:
                # Not supported at all
                raise self.NotSupportedError from e
        r = []
        for raw in macs.splitlines():
            raw = raw.strip()
            match = self.rx_line.match(raw)
            if match:
                mac = match.group("mac")
                interfaces = [i.strip() for i in match.group("interfaces").split(",")]
                interfaces = [i for i in interfaces if not self.is_ignored_interface(i)]
                if not interfaces:
                    continue
                m_type = {"dynamic": "D", "static": "S"}.get(match.group("type").lower())
                if not m_type:
                    continue
                r.append(
                    {
                        "vlan_id": match.group("vlan_id"),
                        "mac": mac,
                        "interfaces": interfaces,
                        "type": m_type,
                    }
                )
        return cast("list[GetMACAddressTableItem]", r)
