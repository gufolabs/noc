# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import StringListParameter, StringParameter, VLANIDParameter


class IAddVlan(BaseInterface):
    vlan_id = VLANIDParameter()
    name = StringParameter()
    tagged_ports = StringListParameter(default=[])
    returns = bool
