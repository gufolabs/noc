# ---------------------------------------------------------------------
# IGetLLDPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import NoBin, defaults

from .base import MACAddressParameter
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
    local_interface: Required[IfName]
    local_interface_id: NotRequired[int | MAC | IPv4]
    neighbors: Required[list[GetLLDPNeighborsNeighbors]]


class IGetLLDPNeighbors(BaseInterface):
    returns = list[GetLLDPNeighbors]
