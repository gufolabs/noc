# ---------------------------------------------------------------------
# Ruckus.ZoneDirector.get_cpe
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_cpe import BaseGetCPE, GetCPE
from noc.core.interface.parameter import (
    MACAddressParameter,
)

from .profile import RuckusZoneDirectorProfile


class Script(BaseGetCPE[RuckusZoneDirectorProfile]):
    name = "Ruckus.ZoneDirector.get_cpe"

    type_map = {"0": "inactive", "1": "active", "2": "approval", "3": "other", "4": "provisioning"}

    def execute(self, **kwargs: Any) -> list[GetCPE] | None:
        r = []
        if self.has_snmp():
            with suppress(TimeoutError):
                for v in self.snmp.getnext("1.3.6.1.4.1.25053.1.2.2.4.1.1.1.1.5"):
                    cpename = v[1]
                    cpeid = v[0][len("1.3.6.1.4.1.25053.1.2.2.4.1.1.1.1.5") + 1 :]
                    # cpename = self.snmp.get("1.3.6.1.4.1.25053.1.2.2.4.1.1.1.1.5." + cpeid)
                    s = str(self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.4.1.1.1.1.2.{cpeid}"))
                    mac = MACAddressParameter().clean(s)  # convert mac
                    # print "%s\n" % mac
                    key = ".".join(str(int(x, 16)) for x in mac.split(":"))  # convert mac - > bytes
                    # print "%s\n" % key
                    status = self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.1.1.2.1.1.3.6.{key}")
                    ip = self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.1.1.2.1.1.10.6.{key}")
                    location = self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.4.1.1.1.1.7.{cpeid}")
                    description = self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.1.1.2.1.1.2.6.{key}")
                    sn = self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.1.1.2.1.1.5.6.{key}")
                    model = self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.1.1.2.1.1.4.6.{key}")
                    version = self.snmp.get(f"1.3.6.1.4.1.25053.1.2.2.1.1.2.1.1.7.6.{key}")
                    r.append(
                        {
                            "vendor": "Ruckus",
                            "model": model,
                            "version": version,
                            "mac": mac,
                            "status": self.type_map[str(status)],
                            "id": cpeid,
                            "global_id": mac,
                            "type": "ap",
                            "name": cpename,
                            "ip": ip,
                            "serial": sn,
                            "description": description,
                            "location": location,
                        }
                    )
                    # print ("%s\n" % r)
                return cast("list[GetCPE] | None", r)
