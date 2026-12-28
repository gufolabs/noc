# ---------------------------------------------------------------------
# Raisecom.RCIOS.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.core.adapters.get_ifindexes import Any, BaseGetIfindexes
from noc.core.mib import mib

from .profile import RaisecomRCIOSProfile


class Script(BaseGetIfindexes[RaisecomRCIOSProfile]):
    name = "Raisecom.RCIOS.get_ifindexes"
    requires = []

    def execute(self, **kwargs: Any) -> dict[str, Any]:
        r = {}
        unknown_interfaces = []
        if self.has_snmp():
            with suppress(TimeoutError):
                for oid, name in self.snmp.getnext(mib["IF-MIB::ifDescr"]):
                    try:
                        v = self.profile.convert_interface_name(name.split()[1].strip())
                    except ValueError as e:
                        self.logger.debug("Ignoring unknown interface %s: %s", name, e)
                        unknown_interfaces.append(name)
                        continue
                    ifindex = int(oid.split(".")[-1])
                    r[v] = ifindex
                if unknown_interfaces:
                    self.logger.info(
                        "%d unknown interfaces has been ignored", len(unknown_interfaces)
                    )
        return r
