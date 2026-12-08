# ----------------------------------------------------------------------
# Alcatel.7324RU.get_capabilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities
from noc.core.mib import mib

from .profile import Alcatel7324RUProfile


class Script(BaseGetCapabilities[Alcatel7324RUProfile]):
    name = "Alcatel.7324RU.get_capabilities"

    # checking "SNMP | MIB | ADSL-MIB" to collect "Interface | xDSL | Line..." metrics
    CHECK_SNMP_GETNEXT = {"SNMP | MIB | ADSL-MIB": mib["ADSL-LINE-MIB::adslLineCoding"]}
