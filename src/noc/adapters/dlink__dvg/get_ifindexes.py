# ---------------------------------------------------------------------
# DLink.DVG.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_ifindexes import BaseGetIfindexes

from .profile import DLinkDVGProfile


class Script(BaseGetIfindexes[DLinkDVGProfile]):
    name = "DLink.DVG.get_ifindexes"
    requires = []
