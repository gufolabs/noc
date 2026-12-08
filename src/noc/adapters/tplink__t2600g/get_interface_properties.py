# ----------------------------------------------------------------------
# TPLink.T2600G.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_interface_properties import BaseGetInterfaceProperties

from .profile import TPLinkT2600GProfile


class Script(BaseGetInterfaceProperties[TPLinkT2600GProfile]):
    name = "TPLink.T2600G.get_interface_properties"

    # SNMP_NAME_TABLE = "IF-MIB::ifName"

    TIMEOUT = 20
    MAX_REPETITIONS = 10
