# ---------------------------------------------------------------------
# Generic.Host.get_discovery_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_discovery_id import BaseGetDiscoveryID, GetDiscoveryID
from noc.core.snmp.error import SNMPError

from .profile import GenericHostProfile


class Script(BaseGetDiscoveryID[GenericHostProfile]):
    """
    Retrieve data for topology discovery
    """

    name = "Generic.Host.get_discovery_id"
    requires = []

    def execute(self, **kwargs: Any) -> GetDiscoveryID:
        data = {}
        with self.cached():
            x_list = (
                self.CLISyntaxError,
                self.NotSupportedError,
                self.UnexpectedResultError,
                SNMPError,
            )
            # Get Chassis Id
            with self.ignored_exceptions(x_list):
                r = self.scripts.get_chassis_id()
                data["chassis_mac"] = r
            # Get fqdn
            with self.ignored_exceptions(x_list):
                r = self.scripts.get_fqdn()
                data["hostname"] = r
        return cast("GetDiscoveryID", data)
