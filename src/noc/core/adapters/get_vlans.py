# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import VLANID


class GetVlansItem(TypedDict, total=False):
    """VLAN record.

    Attributes:
        vlan_id: VLAN ID
        name: VLAN name
    """

    vlan_id: Required[VLANID]
    name: NotRequired[str]


class IGetVlans(BaseInterface):
    """VLANs."""

    returns = list[GetVlansItem]
    preview = "NOC.sa.managedobject.scripts.ShowVLANs"


class BaseGetVlans[Q: BaseProfile = BaseProfile](BaseScript[list[GetVlansItem], Q]):
    """Get VLANs configured on the device.

    Result is a list of VLANs (ID and name).
    """

    def execute(self, **kwargs: Any) -> list[GetVlansItem]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetVlansItem]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetVlansItem]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetVlans
