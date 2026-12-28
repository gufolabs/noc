# ---------------------------------------------------------------------
# IGetLLDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import MACAddressParameter
from noc.core.interface.schema import NoBin, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName, IPv4

# MACAddressParameter is re-exported: imported by adapters
__all__ = ["IGetLLDPNeighbors", "MACAddressParameter"]

#
# LLDP neighbor information
#
# Rules:
# local_inteface must be filled with interface name (will be cleaned automatically)
#
# local_interface_id depens upon how the box advertises own interfaces:
#
# If interfaces advertised with macAddress(3) LldpPortIdSubtype,
# local_interface_id must be set to interface MAC address
# (will be cleaned automatically)
#
# If interface advertised with networkAddress(4) LldpPortIdSubtype,
# local_interface_id must be set to interface IP address
#
# If interfaces advertised with interfaceName(5) LldpPortIdSubtype,
# local_interface_id must be left empty or ommited.
#
# If interfaces advertised with local(7) LldpPortIdSubtype,
# local_interface_id must be set to local identifier
#
# Remote port handling solely depends upon remote_port_subtype:
#
# For macAddress(3) - convert to common normalized form
#
# For networkAddress(4) - return as IP address
#
# For interfaceName(5) - return untouched
#
# For local(7) - convert to integer and return untouched
#


class GetLLDPNeighborsNeighbors(TypedDict, total=False):
    """LLDP neighbor entry (remote side of a link).

    Attributes:
        remote_chassis_id_subtype: ChassisIDSubtype of the remote chassis ID (LLDP subtype: 4 - MAC, 5 - Network address, 7 - Local)
        remote_chassis_id: remote chassis ID (MAC, IPv4 or local string, depends on subtype)
        remote_port_subtype: PortIDSubtype of the remote port ID (LLDP subtype: 3 - MAC, 4 - Network address, 5 - Interface name, 7 - Local)
        remote_port: remote port ID (depends on subtype)
        remote_port_description: remote port description
        remote_system_name: remote system name (LLDP SystemName TLV)
        remote_system_description: remote system description (LLDP SystemDescription TLV)
        remote_mgmt_address: remote management address (LLDP ManagementAddress TLV)
        remote_capabilities: remote system capabilities bitmask (LLDP SystemCapabilities TLV)
    """

    remote_chassis_id_subtype: Required[Annotated[int, defaults(remote_chassis_id_subtype=4)]]
    remote_chassis_id: Required[Annotated[MAC, NoBin()] | IPv4 | str]
    remote_port_subtype: Required[Annotated[int, defaults(remote_port_subtype=5)]]
    remote_port: Required[Annotated[MAC, NoBin()] | Annotated[IPv4, NoBin()] | str]
    remote_port_description: NotRequired[str]
    remote_system_name: NotRequired[str]
    remote_system_description: NotRequired[str]
    remote_mgmt_address: NotRequired[IPv4]
    remote_capabilities: Required[Annotated[int, defaults(remote_capabilities=0)]]


class GetLLDPNeighbors(TypedDict, total=False):
    """LLDP neighbors for a local interface.

    Attributes:
        local_interface: local interface name
        local_interface_id: local port ID advertised to neighbors (MAC, IPv4 or interface name; omit when port ID subtype is Interface name)
        neighbors: list of neighbor entries
    """

    local_interface: Required[IfName]
    local_interface_id: NotRequired[int | MAC | IPv4]
    neighbors: Required[list[GetLLDPNeighborsNeighbors]]


class IGetLLDPNeighbors(BaseInterface):
    """LLDP neighbors."""

    returns = list[GetLLDPNeighbors]


class BaseGetLLDPNeighbors[Q: BaseProfile = BaseProfile](BaseScript[list[GetLLDPNeighbors], Q]):
    """Get LLDP (Link Layer Discovery Protocol) neighbors.

    Result is a list of local interfaces with their LLDP neighbors.
    Discovery uses the result to build physical topology:
    remote chassis is resolved by chassis ID subtype (MAC, network
    address, local), unknown neighbors are registered by management
    address, and Link objects are created between local and remote
    interfaces.
    """

    def execute(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetLLDPNeighbors]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetLLDPNeighbors
