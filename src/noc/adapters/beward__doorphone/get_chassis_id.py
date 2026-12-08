# ---------------------------------------------------------------------
# Beward.Doorphone.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID

from .profile import BewardDoorphoneProfile


class Script(BaseGetChassisID[BewardDoorphoneProfile]):
    name = "Beward.Doorphone.get_chassis_id"
    cache = True
