# ---------------------------------------------------------------------
# HP.OfficeConnect.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.igetinterfaces import BaseGetInterfaces

from .profile import HPOfficeConnectProfile


class Script(BaseGetInterfaces[HPOfficeConnectProfile]):
    name = "HP.OfficeConnect.get_interfaces"

    SNMP_IF_DESCR_TABLE = "IF-MIB::ifName"
