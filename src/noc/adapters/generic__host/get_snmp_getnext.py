# ---------------------------------------------------------------------
# Generic.Host.get_snmp_getnext
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.get_snmp_getnext import BaseGetSNMPGetNext

from .profile import GenericHostProfile


class Script(BaseGetSNMPGetNext[GenericHostProfile]):
    name = "Generic.Host.get_snmp_getnext"
    requires = []

    def execute(self, oid, community_suffix=None, bulk=True, min_index=None, max_index=None):
        try:
            return list(self.snmp.getnext(oid=oid, community_suffix=community_suffix))
        except self.snmp.TimeOutError:
            return None
