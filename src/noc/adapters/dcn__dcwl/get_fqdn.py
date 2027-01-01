# ---------------------------------------------------------------------
# DCN.DCWL.get_fqdn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN

from .profile import DCNDCWLProfile


class Script(BaseGetFQDN[DCNDCWLProfile]):
    name = "DCN.DCWL.get_fqdn"

    def execute_snmp(self, **kwargs) -> str:
        # device does not support SNMP
        msg = "device does not support SNMP"
        raise NotImplementedError(msg)

    def execute_cli(self, **kwargs) -> str:
        """
        get device hostname
        """
        result = ""
        responce = self.cli("get host")
        for line in responce.splitlines():
            sysname_str = line.split(" ", 1)
            if sysname_str[0] == "id":
                result = sysname_str[1].strip()
                break
        return result
