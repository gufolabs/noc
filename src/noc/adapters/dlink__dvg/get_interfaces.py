# ---------------------------------------------------------------------
# DLink.DVG.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinterfaces import BaseGetInterfaces

from .profile import DLinkDVGProfile


class Script(BaseGetInterfaces[DLinkDVGProfile]):
    name = "DLink.DVG.get_interfaces"
    cache = True
