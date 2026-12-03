# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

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

    interface = IAddVlan
