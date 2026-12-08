# ---------------------------------------------------------------------
# ZTE.ZXR10.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import ZTEZXR10Profile


class Script(BaseGetChassisID[ZTEZXR10Profile]):
    name = "ZTE.ZXR10.get_chassis_id"
    cache = True
    always_prefer = "S"
