# ---------------------------------------------------------------------
# Maipu.OS.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetinterfaces import BaseGetInterfaces

from .profile import MaipuOSProfile


class Script(BaseGetInterfaces[MaipuOSProfile]):
    name = "Maipu.OS.get_interfaces"
