# ---------------------------------------------------------------------
# OS.Linux.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetifindexes import BaseGetIfindexes

from .profile import OSLinuxProfile


class Script(BaseGetIfindexes[OSLinuxProfile]):
    name = "OS.Linux.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
