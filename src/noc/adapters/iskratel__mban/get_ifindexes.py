# ---------------------------------------------------------------------
# Iskratel.MBAN.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetifindexes import BaseGetIfindexes

from .profile import IskratelMBANProfile


class Script(BaseGetIfindexes[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_ifindexes"

    INTERFACE_NAME_OID = "IF-MIB::ifName"
