# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import VLANID


class GetVlansItem(TypedDict, total=False):
    vlan_id: Required[VLANID]
    name: NotRequired[str]


class IGetVlans(BaseInterface):
    returns = list[GetVlansItem]
    preview = "NOC.sa.managedobject.scripts.ShowVLANs"
