# ---------------------------------------------------------------------
# Eltex.MES24xx.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_ifindexes import BaseGetIfindexes

from .profile import EltexMES24xxProfile


class Script(BaseGetIfindexes[EltexMES24xxProfile]):
    name = "Eltex.MES24xx.get_ifindexes"
    INTERFACE_NAME_OID = "IF-MIB::ifName"
