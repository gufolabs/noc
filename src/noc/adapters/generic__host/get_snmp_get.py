# ---------------------------------------------------------------------
# Generic.Host.get_snmp_get
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_snmp_get import BaseGetSNMPGet

from .profile import GenericHostProfile


class Script(BaseGetSNMPGet[GenericHostProfile]):
    name = "Generic.Host.get_snmp_get"
    requires = []

    def execute(self, oid, **kwargs: Any):
        try:
            return self.snmp.get(oid)
        except TimeoutError:
            return None
