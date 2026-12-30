# ---------------------------------------------------------------------
# Iskratel.MBAN.get_arp
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_arp import BaseGetARP, GetARPItem

from .profile import IskratelMBANProfile


class Script(BaseGetARP[IskratelMBANProfile]):
    name = "Iskratel.MBAN.get_arp"

    rx_line = re.compile(
        r"^(?P<ip>[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\s+\S+\s+(?P<mac>\S+)\s+"
        r"\S+\s+\d+\s+\d+\s+(?P<interface>\S+)\s*\n",
        re.MULTILINE,
    )

    def execute(self, **kwargs: Any) -> list[GetARPItem]:
        return cast(
            "list[GetARPItem]",
            [match.groupdict() for match in self.rx_line.finditer(self.cli("show arp"))],
        )
