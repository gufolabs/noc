# ---------------------------------------------------------------------
# IGetSwitchport
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults

from .types import VLANID, IfName

#
# All L2 switched interfaces on box
# Port-channel members must be returned as elements in "members" field,
# Not as separate entry
#
# For Q-in-Q tunneling both "802.1Q Enabled" and "802.1ad Tunnel"
# must be set to True, while "untagged" must contain top label
#

GetSwitchportItem = TypedDict(
    "GetSwitchportItem",
    {
        "interface": Required[IfName],
        "status": Required[Annotated[bool, defaults(status=False)]],
        "description": NotRequired[str],
        "802.1Q Enabled": Required[Annotated[bool, defaults(**{"802.1Q Enabled": False})]],
        "802.1ad Tunnel": Required[Annotated[bool, defaults(**{"802.1ad Tunnel": False})]],
        "untagged": NotRequired[VLANID],
        "tagged": Required[list[VLANID]],
        "members": Required[list[IfName]],
    },
    total=False,
)


class IGetSwitchport(BaseInterface):
    returns = list[GetSwitchportItem]
