# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import StringListParameter, StringParameter, VLANIDParameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IAddVlan(BaseInterface):
    """Add a VLAN to the device."""

    vlan_id = VLANIDParameter()
    name = StringParameter()
    tagged_ports = StringListParameter(default=[])
    returns = bool


class BaseAddVlan[Q: BaseProfile = BaseProfile](BaseScript[bool, Q]):
    """Base class for add_vlan scripts"""

    def execute(
        self, *, vlan_id: int, name: str, tagged_ports: list[str] | None = None, **kwargs: Any
    ) -> bool:
        return super().execute(vlan_id=vlan_id, name=name, tagged_ports=tagged_ports, **kwargs)

    def execute_cli(
        self,
        *,
        vlan_id: int | None = None,
        name: str | None = None,
        tagged_ports: list[str] | None = None,
        **kwargs: Any,
    ) -> bool:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IAddVlan
