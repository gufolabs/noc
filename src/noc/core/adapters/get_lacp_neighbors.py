# ---------------------------------------------------------------------
# IGetLACPNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IfName


class GetLACPNeighborsBundle(TypedDict):
    """LACP member (bundle) record.

    Attributes:
        interface: member interface
        local_port_id: local LACP port ID
        remote_system_id: remote LACP system ID (MAC)
        remote_port_id: remote LACP port ID
    """

    interface: Required[IfName]
    local_port_id: Required[int]
    remote_system_id: Required[MAC]
    remote_port_id: Required[int]


class GetLACPNeighbors(TypedDict):
    """LACP aggregation group record.

    Attributes:
        lag_id: aggregation group ID
        interface: aggregation group (LAG) interface
        system_id: local LACP system ID (MAC)
        bundle: list of member (bundle) records
    """

    lag_id: Required[int]
    interface: Required[IfName]
    system_id: Required[MAC]
    bundle: Required[list[GetLACPNeighborsBundle]]


class IGetLACPNeighbors(BaseInterface):
    """LACP neighbors."""

    returns = list[GetLACPNeighbors]


class BaseGetLACPNeighbors[Q: BaseProfile = BaseProfile](BaseScript[list[GetLACPNeighbors], Q]):
    """Get LACP (Link Aggregation Control Protocol) neighbors.

    Result is a list of aggregation groups with their member ports
    and remote system/port IDs.
    """

    def execute(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetLACPNeighbors]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetLACPNeighbors
