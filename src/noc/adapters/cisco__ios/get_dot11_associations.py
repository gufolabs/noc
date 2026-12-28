# ---------------------------------------------------------------------
# Cisco.IOS.get_dot11_associations
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any

# NOC modules
from noc.core.adapters.get_dot11_associations import (
    BaseGetDot11Associations,
    GetDot11AssociationsItem,
)

from .profile import CiscoIOSProfile


class Script(BaseGetDot11Associations[CiscoIOSProfile]):
    name = "Cisco.IOS.get_dot11_associations"
    rx_assoc_line = re.compile(
        r"^(?P<mac>[0-9a-f]{4}\.[0-9a-f]{4}\.[0-9a-f]{4}) (?P<ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetDot11AssociationsItem]:
        try:
            assoc = self.cli("show dot11 associations")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e
        return [
            {"mac": match.group("mac"), "ip": match.group("ip")}
            for match in self.rx_assoc_line.findall(assoc)
        ]
