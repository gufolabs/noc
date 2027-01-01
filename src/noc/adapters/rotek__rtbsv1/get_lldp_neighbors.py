# ---------------------------------------------------------------------
# Rotek.RTBSv1.get_lldp_neighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_lldp_neighbors import BaseGetLLDPNeighbors, GetLLDPNeighbors
from noc.core.snmp.render import render_mac

from .profile import RotekRTBSv1Profile


class Script(BaseGetLLDPNeighbors[RotekRTBSv1Profile]):
    name = "Rotek.RTBSv1.get_lldp_neighbors"

    def get_remote_ports_data(self, ports: dict | None = None) -> list[str]:
        """
        Get port description: Tx-packets, Rx-packets, signal and noise levels
        Args:
            ports: Dict of ports
        Returns:
            A list of port description
        """

        ent_oid = self.profile.get_ent_oid(self)
        base_oid_start = f"{ent_oid}.3.10.1.3.2.1"
        base_oid_end = "6.236.76.77.86"

        if ports is None:
            ports = {}

        description_map, ports_description = (
            {
                "TxBytes": "3",
                "RxBytes": "4",
                "Signal Level": "5",
                "Noise Level": "6",
            },
            [],
        )

        for device_index in ports.keys():
            result = []
            for descr_name, oid_index in description_map.items():
                response = self.snmp.get(
                    f"{base_oid_start}.{oid_index}.{base_oid_end}.{device_index}"
                )
                result.append(
                    f"{descr_name}: {response}" + " bytes"
                    if oid_index in ("3", "4")
                    else f"{descr_name}: {response}" + " dBm"
                )
            ports_description.append(", ".join(result))

        return ports_description

    def get_remote_devices_info(self) -> tuple[list[str], list[str], str]:
        """
        Get remote devices information: MAC-addresses and ports
        Returns:
            A tuple containing lists of MAC addresses and ports
        """
        ent_oid = self.profile.get_ent_oid(self)
        base_oid = f"{ent_oid}.3.10.1.3.2.1"

        for index in range(1, 3):
            if index == 1:
                macs = [
                    mac
                    for _, mac in self.snmp.getnext(
                        f"{base_oid}.{index!s}",
                        display_hints={f"{base_oid}.{index!s}": render_mac},
                    )
                ]
            else:
                ports = {
                    ".".join(reversed(oid.split(".")[-1:-3:-1])): str(port)
                    for oid, port in self.snmp.getnext(f"{base_oid}.{index!s}")
                }

        port_description = self.get_remote_ports_data(ports=ports)

        return macs, list(ports.values()), port_description

    def execute_snmp(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        ent_oid = self.profile.get_ent_oid(self)
        result, neighbors = (
            {
                "local_interface": "ath0",
                "local_interface_id": self.snmp.get(
                    f"{ent_oid}.3.10.1.2.1.1.1.6",
                    display_hints={f"{ent_oid}.3.10.1.2.1.1.1.6": render_mac},
                ),
            },
            [],
        )

        macs, ports, ports_description = self.get_remote_devices_info()

        neighbors.extend(
            {
                "remote_chassis_id_subtype": 4,
                "remote_chassis_id": macs[index],
                "remote_port_subtype": 5,
                "remote_port": ports[index],
                "remote_port_description": ports_description[index],
            }
            for index in range(len(macs))
        )

        result["neighbors"] = neighbors
        return cast("list[GetLLDPNeighbors]", [result])
