# ---------------------------------------------------------------------
# Ericsson.SEOS.get_ifindexes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# NOC modules
from noc.core.adapters.get_ifindexes import Any, BaseGetIfindexes
from noc.core.mib import mib

from .profile import EricssonSEOSProfile


class Script(BaseGetIfindexes[EricssonSEOSProfile]):
    name = "Ericsson.SEOS.get_ifindexes"
    cache = True
    requires = []

    MAX_GETNEXT_RETIRES = 0

    def get_getnext_retires(self):
        return self.MAX_GETNEXT_RETIRES

    def execute_snmp(self, **kwargs: Any) -> dict[str, Any]:
        r = {}
        unknown_interfaces = []
        d = {}
        for doid, descr in self.snmp.getnext(
            mib["IF-MIB::ifDescr"], max_retries=self.get_getnext_retires()
        ):
            dindex = int(doid.split(".")[-1])
            d[dindex] = descr
        for oid, name in self.snmp.getnext(
            mib["IF-MIB::ifName"], max_retries=self.get_getnext_retires()
        ):
            index = int(oid.split(".")[-1])
            if not name:
                continue
            if r.get(name):
                name = f"{name}-{d[index]}"
            try:
                v = self.profile.convert_interface_name(name.strip())
            except ValueError as e:
                self.logger.debug("Ignoring unknown interface %s: %s", name, e)
                unknown_interfaces.append(name)
                continue
            r[v] = index
        if unknown_interfaces:
            self.logger.info("%d unknown interfaces has been ignored", len(unknown_interfaces))
        return r
