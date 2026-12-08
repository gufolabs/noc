# ---------------------------------------------------------------------
# IGetUDLDNeighbors
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IfName


class UdldState(StrEnum):
    """UDLD link states.

    Attributes:
        BIDIRECTIONAL: link is bidirectional (normal)
    """

    BIDIRECTIONAL = "BIDIRECTIONAL"


class GetUDLDNeighbors(TypedDict):
    """UDLD neighbor record.

    Attributes:
        local_device: local device ID
        local_interface: local interface
        remote_device: remote device ID
        remote_interface: remote interface
        state: UDLD link state (UdldState)
    """

    local_device: Required[str]
    local_interface: Required[IfName]
    remote_device: Required[str]
    remote_interface: Required[str]
    state: Required[UdldState]


class IGetUDLDNeighbors(BaseInterface):
    """UDLD neighbors."""

    returns = list[GetUDLDNeighbors]


class BaseGetUDLDNeighbors[Q: BaseProfile = BaseProfile](BaseScript[list[GetUDLDNeighbors], Q]):
    """Get UDLD (Unique Identification Link Detection Protocol) neighbors.

    Result is a list of links with local/remote devices and
    interfaces and the UDLD link state.
    """

    def execute(self, **kwargs: Any) -> list[GetUDLDNeighbors]:
        return super().execute(**kwargs)

    interface = IGetUDLDNeighbors
