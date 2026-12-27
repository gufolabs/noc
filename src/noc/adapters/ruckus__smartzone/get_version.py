# ---------------------------------------------------------------------
# Ruckus.SmartZone.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import RuckusSmartZoneProfile


class Script(BaseGetVersion[RuckusSmartZoneProfile]):
    name = "Ruckus.SmartZone.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        # Try SNMP first
        if self.has_snmp():
            with suppress(TimeoutError):
                platform = self.snmp.get("1.3.6.1.2.1.1.1.0", cached=True)
                serial = self.snmp.get("1.3.6.1.4.1.25053.1.4.1.1.1.15.13.0", cached=True)
                return {
                    "vendor": "Ruckus",
                    "version": "3.4.1.0.38",  # no oid
                    "platform": platform,
                    "attributes": {"Serial Number": serial},
                }

        # Fallback to CLI
        msg = "Not implemented"
        raise Exception(msg)
