# ---------------------------------------------------------------------
# Beward.Doorphone.get_interface_status_ex
# ---------------------------------------------------------------------
# Copyright (C) 2023-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interface_status_ex import BaseGetInterfaceStatusEx

from .profile import BewardDoorphoneProfile


class Script(BaseGetInterfaceStatusEx[BewardDoorphoneProfile]):
    name = "Beward.Doorphone.get_interface_status_ex"
