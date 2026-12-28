# ---------------------------------------------------------------------
# HP.Aruba.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# Python modules
from typing import Any

# NOC modules
from noc.core.adapters.get_fqdn import BaseGetFQDN
from noc.core.text import parse_kv

from .profile import HPArubaProfile


class Script(BaseGetFQDN[HPArubaProfile]):
    name = "HP.Aruba.get_fqdn"

    parse_map = {
        "hostname": "hostname",
    }

    def execute_cli(self, **kwargs: Any) -> str:
        v = self.cli("show system", cached=True)
        v = parse_kv(self.parse_map, v)
        return v["hostname"]
