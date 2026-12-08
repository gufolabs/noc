# ---------------------------------------------------------------------
# Rotek.RTBSv1.get_capabilities
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.core.adapters.get_capabilities import BaseGetCapabilities
from noc.core.mib import mib
from noc.core.snmp.error import SNMPError

from .profile import RotekRTBSv1Profile


class Script(BaseGetCapabilities[RotekRTBSv1Profile]):
    name = "Rotek.RTBSv1.get_capabilities"
    cache = True

    def get_enterprise_id(self, version=None):
        """
        Returns EnterpriseID number from sysObjectID
        """
        if self.credentials.get("snmp_ro"):
            with suppress(self.snmp.TimeOutError, SNMPError):
                r = self.snmp.get(mib["SNMPv2-MIB::sysORID", 4], version=version)
                if r is None:
                    r = getattr(self, "_ent_id", None)
                elif len(r.split(".")) < 6:
                    # Bad values
                    r = self.snmp.getnext(
                        "1.3.6.1.4.1", bulk=False, version=version, only_first=True
                    )
                    if r:
                        r = r[0][0]
                return r

    # def execute_platform(self, caps):
    # if self.match_version(platform__regex="^WILI*"):
    # caps["CPE | AP"] = True
