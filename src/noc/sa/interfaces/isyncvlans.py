# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import DictListParameter, StringListParameter, StringParameter, VLANIDParameter
from .types import VLANID


class SyncVlans(TypedDict):
    created: Required[list[VLANID]]
    removed: Required[list[VLANID]]


class ISyncVlans(BaseInterface):
    vlans = DictListParameter(
        attrs={"vlan_id": VLANIDParameter(), "name": StringParameter(required=False)}
    )
    tagged_ports = StringListParameter(default=[])
    returns = SyncVlans
