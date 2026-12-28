# ---------------------------------------------------------------------
# IGetPortchannel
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

from .types import IfName


class GetPortchannelItem(TypedDict):
    """Port channel (aggregation group) record.

    Attributes:
        interface: port channel interface
        members: list of member interfaces
        type: aggregation type (LACP, PAgP, static)
    """

    interface: Required[IfName]
    members: Required[list[IfName]]
    type: Required[str]


class IGetPortchannel(BaseInterface):
    """
    Get port-channel information
    """

    returns = list[GetPortchannelItem]
    preview = "NOC.sa.managedobject.scripts.ShowPortChannel"


class BaseGetPortchannel[Q: BaseProfile = BaseProfile](BaseScript[list[GetPortchannelItem], Q]):
    """Get port channel (link aggregation) information.

    Result is a list of port channels with their member interfaces
    and aggregation type.
    """

    def execute(self, **kwargs: Any) -> list[GetPortchannelItem] | None:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetPortchannelItem] | None:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetPortchannelItem] | None:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetPortchannel
