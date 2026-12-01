# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface

from .base import VLANIDParameter


class IHasVlan(BaseInterface):
    vlan_id = VLANIDParameter()
    returns = bool
