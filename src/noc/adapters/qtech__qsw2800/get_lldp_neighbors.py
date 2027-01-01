# ---------------------------------------------------------------------
# Qtech.QSW.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors, GetLLDPNeighbors

from .profile import QtechQSW2800Profile


class Script(BaseGetLLDPNeighbors[QtechQSW2800Profile]):
    name = "Qtech.QSW2800.get_lldp_neighbors"

    rx_int = re.compile(
        r"^Port name\s+:\s+(?P<interface>.+)\n"
        r"Port Remote Counter\s+:\s+(?P<count>\d+)\n"
        r"TimeMark\s+:\d+\n"
        r"ChassisIdSubtype\s+:(?P<chassis_subtype>\d+)\n"
        r"ChassisId\s+:(?P<chassis_id>.+)\n"
        r"PortIdSubtype\s+:(?P<port_subtype>.+)\n"
        r"PortId\s+:(?P<port_id>.+)"
        r"(?:\nPortDesc\s+:(?P<port_descr>.+))?"
        r"(?:\nSysName\s+:(?P<remote_system_name>.+))?",
        re.MULTILINE,
    )

    rx_mac = re.compile(r"^[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4}$")

    def execute_cli(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        result = []
        try:
            lldp = self.cli("show lldp neighbors interface")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e

        for match in self.rx_int.finditer(lldp):
            if match.group("count") == 0:
                continue
            result.append(
                {
                    "local_interface": match.group("interface"),
                    "neighbors": [
                        {
                            "remote_chassis_id_subtype": match.group("chassis_subtype"),
                            "remote_chassis_id": match.group("chassis_id"),
                            "remote_system_name": match.group("remote_system_name") or None,
                            "remote_port_subtype": {
                                "Interface alias": 1,
                                "Port component": 2,
                                "Local": 7,
                                "Interface": 5,
                                "MAC address": 3,
                            }[match.group("port_subtype")],
                            "remote_port": match.group("port_id"),
                            "remote_port_description": match.group("port_descr") or None,
                        }
                    ],
                }
            )
        return cast("list[GetLLDPNeighbors]", result)
