# ---------------------------------------------------------------------
# Generic.Host.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN
from noc.core.mib import mib

from .profile import GenericHostProfile


class Script(BaseGetFQDN[GenericHostProfile]):
    name = "Generic.Host.get_fqdn"

    SNMP_SYSNAME_OID = mib["SNMPv2-MIB::sysName", 0]

    def execute_snmp(self, **kwargs) -> str:
        # sysName.0
        v = self.snmp.get(self.get_sysname_oid())
        if v:
            return v
        raise NotImplementedError

    def get_sysname_oid(self):
        return self.SNMP_SYSNAME_OID
