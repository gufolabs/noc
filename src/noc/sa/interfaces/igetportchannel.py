# ---------------------------------------------------------------------
# IGetPortchannel
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IfName


class GetPortchannelItem(TypedDict):
    interface: Required[IfName]
    members: Required[list[IfName]]
    type: Required[str]


class IGetPortchannel(BaseInterface):
    """
    Get port-channel information
    """

    returns = list[GetPortchannelItem]
    preview = "NOC.sa.managedobject.scripts.ShowPortChannel"
