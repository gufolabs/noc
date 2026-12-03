# ---------------------------------------------------------------------
# Vector.Lambda.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetcapabilities import BaseGetCapabilities
from noc.core.mib import mib

from .profile import VectorLambdaProfile


class Script(BaseGetCapabilities[VectorLambdaProfile]):
    name = "Vector.Lambda.get_capabilities"

    SNMP_GET_CHECK_OID = mib["SNMPv2-MIB::sysDescr", 0]
