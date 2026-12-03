# ---------------------------------------------------------------------
# Cisco.WLC.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinterfaces import BaseGetInterfaces

from .profile import CiscoWLCProfile


class Script(BaseGetInterfaces[CiscoWLCProfile]):
    name = "Cisco.WLC.get_interfaces"
