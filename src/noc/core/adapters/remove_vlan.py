# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import VLANIDParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IRemoveVlan(BaseInterface):
    """Remove a VLAN from the device."""

    vlan_id = VLANIDParameter()
    returns = bool


class BaseRemoveVlan[Q: BaseProfile = BaseProfile](BaseScript[bool, Q]):
    """Base class for remove_vlan scripts"""

    def execute(self, *, vlan_id: int, **kwargs: Any) -> bool:
        return super().execute(vlan_id=vlan_id, **kwargs)

    interface = IRemoveVlan
