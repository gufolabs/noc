# ---------------------------------------------------------------------
# Eltex.WOPLR.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces

from .profile import EltexWOPLRProfile


class Script(BaseGetInterfaces[EltexWOPLRProfile]):
    name = "Eltex.WOPLR.get_interfaces"
